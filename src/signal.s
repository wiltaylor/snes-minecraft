; A pulse visits a face-connected set of gilt tiles, and toggles attached
; devices. Keep every address until the queue drains so loops and paths
; meeting at a device cannot toggle it twice. Work is bounded to a single
; node per tick. The live queue is kept with the terrain across saves.
.a16
.i16
send_pulse:
    ldx hit_addr
    jsr begin_pulse
    bcs @busy
    lda #S_BEACON
    sta sfx
    lda #6
    jmp notify
@busy:
    lda #7
    jmp notify

begin_pulse:
    lda f:PULSE_END
    bne @busy
    txa
    sta f:PULSE_QUEUE
    lda #0
    sta f:PULSE_HEAD
    lda #2
    sta f:PULSE_END
    clc
    rts
@busy:
    sec
    rts

switch_lamp:
    lda #S_UI
    sta sfx
    ldx hit_addr
    lda hit_item
    jsr pulse_lamp
    jmp aim

pulse_lamp:
    cmp #IT_LAMP
    beq :+
    lda #IT_LAMP
    jmp edit
:   lda #IT_DIM
    jmp edit

tick_pulse:
    lda standing_pad
    cmp last_pad
    beq @service
    sta last_pad
    inc save_due
    tax
    beq @service
    jsr begin_pulse
@service:
    lda f:PULSE_END
    beq @idle
    lda f:PULSE_HEAD
    cmp f:PULSE_END
    bcc @visit
    lda #0
    sta f:PULSE_HEAD
    sta f:PULSE_END
@idle:
    rts
@visit:
    tax
    inc a
    inc a
    sta f:PULSE_HEAD
    lda f:PULSE_QUEUE,x
    sta pulse_origin
    tax
    lda f:WORLD,x
    and #255
    cmp #IT_LAMP
    beq pulse_lamp
    cmp #IT_DIM
    beq pulse_lamp
    cmp #IT_CASE
    beq @gate
    cmp #IT_OPEN
    bne @line
@gate:
    stx hit_addr
    sta hit_item
    jmp toggle_gate
@line:
    cmp #IT_SPRING
    beq @spread
    cmp #IT_GILT
    beq @on
    cmp #IT_CHARGED
    bne @idle
    lda #IT_GILT
    bra @flip
@on:
    lda #IT_CHARGED
@flip:
    ; Both states occupy the same opaque volume.
    byte_a
    sta f:WORLD,x
    word_a
    inc changed
@spread:
    ; Never carry across a map edge while testing a neighbour.
    lda pulse_origin
    and #$03f0
    beq :+
    lda pulse_origin
    sec
    sbc #16
    jsr probe_pulse
:   lda pulse_origin
    and #$03f0
    cmp #$03f0
    beq :+
    lda pulse_origin
    clc
    adc #16
    jsr probe_pulse
:   lda pulse_origin
    cmp #1024
    bcc :+
    sbc #1024
    jsr probe_pulse
:   lda pulse_origin
    cmp #$fc00
    bcs :+
    adc #1024
    jsr probe_pulse
:   lda pulse_origin
    and #15
    beq :+
    lda pulse_origin
    dec a
    jsr probe_pulse
:   lda pulse_origin
    and #15
    cmp #15
    beq @end
    lda pulse_origin
    inc a
    jmp probe_pulse
@end:
    rts

; Normalize every gate contact to the overhead rail. The two open
; cells below a retracted rail remain valid contacts for closing it.
probe_pulse:
    tax
    lda f:WORLD,x
    and #255
    beq @opening
    cmp #IT_GILT
    beq @add
    cmp #IT_CHARGED
    beq @add
    cmp #IT_LAMP
    beq @add
    cmp #IT_DIM
    beq @add
    cmp #IT_CASE
    beq @add
    cmp #IT_OPEN
    beq @add
    cmp #IT_GATE
    beq @lower
    cmp #IT_PANEL
    bne @end
    inx
    bra @add
@lower:
    inx
    inx
    bra @add
@opening:
    txa
    and #15
    cmp #15
    beq @end
    inx
    lda f:WORLD,x
    and #255
    cmp #IT_OPEN
    beq @add
    txa
    and #15
    cmp #15
    beq @end
    inx
    lda f:WORLD,x
    and #255
    cmp #IT_OPEN
    bne @end
@add:
    stx pulse_candidate
    lda f:PULSE_END
    tax
@seen:
    dex
    dex
    lda f:PULSE_QUEUE,x
    cmp pulse_candidate
    beq @end
    cpx #0
    bne @seen
    lda f:PULSE_END
    cmp #256
    bcs @limit
    tax
    lda pulse_candidate
    sta f:PULSE_QUEUE,x
    txa
    clc
    adc #2
    sta f:PULSE_END
@end:
    rts
@limit:
    lda #8
    jmp notify
