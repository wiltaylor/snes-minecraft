; Time of day uses a wrapping 16-bit clock. The sky gradient follows
; camera pitch while the sun and sea change palette through the day.
.a16
.i16
update_clock:
    inc clock_time
    inc clock_time
    lda clock_time
    bne :+
    inc day_count
:   and #$f800
    cmp sun_phase
    beq :+
    sta sun_phase
    inc light_dirty
    inc changed
:   lda pitch
    and #255
    asl
    tax
    lda f:$c51900,x
    clc
    adc sun_phase
    sta sky_script
    rts

.a8
init_sky:
    lda #3
    sta $4370
    lda #$21
    sta $4371
    lda #$d9
    sta $4374
    ldx sky_script
    stx $4372
    rts

load_light:
    stz light_dirty
    lda #$ff
    sta wave_phase
    stz $2121
    stz $4300
    lda #$22
    sta $4301
    ldx sun_phase
    lda submerged
    beq :+
    ldx #0
    lda #$fa
    bra :++
:   lda #$d9
:   stx $4302
    sta $4304
    ldx #256
    stx $4305
    lda #1
    sta $420b
    lda #208
    sta $2121
    ldx #32
    stx $4305
    lda #1
    sta $420b
    lda #192
    sta $2121
    lda #$c2
    sta $4304
    lda pick_level
    asl
    asl
    asl
    asl
    asl
    sta $4302
    lda #$4d
    sta $4303
    ldx #32
    stx $4305
    lda #1
    sta $420b
    rts

; Animate even while the camera is at rest. A complete picture upload
; takes precedence over this small palette transfer.
animate_waves:
    lda submerged
    bne @end
    lda frame
    asl
    and #$f0
    cmp wave_phase
    beq @end
    sta wave_phase
    sta $4302
    lda sun_phase+1
    ora #6
    sta $4303
    lda #$d9
    sta $4304
    lda #48
    sta $2121
    stz $4300
    lda #$22
    sta $4301
    ldx #16
    stx $4305
    lda #1
    sta $420b
@end:
    rts
