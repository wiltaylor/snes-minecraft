; Sunfinches circle gently at head height. Gloomwings approach only at
; night, and are banished by restoring all three shrines.
.a16
.i16
init_flock:
    ldx #0
:   lda #1
    sta cr_wait,x
    stz cr_hp,x
    stz cr_visible,x
    stz cr_blink,x
    txa
    clc
    adc #32
    tax
    cmp #96
    bcc :-
    rts

wildlife:
    stz mob_target
    lda #$7fff
    sta cr_near
    stz cr_visible_n
    stz cr_ambient
    lda submerged
    bne @day
    lda creative
    bne @day
    lda lit_count
    cmp #3
    bcs @day
    lda clock_time
    cmp #$3800
    bcc @night
    cmp #$c000
    bcc @day
@night:
    inc cr_ambient
@day:
    lda cr_ambient
    cmp cr_night
    beq @continue
    sta cr_night
    jsr init_flock
@continue:
    inc cr_ticks
    stz cr_index
@next:
    ldx cr_index
    stz cr_visible,x
    lda cr_hp,x
    bne @alive
    lda cr_wait,x
    beq @spawn
    dec cr_wait,x
    bra @end
@spawn:
    jsr spawn_flyer
    bra @end
@alive:
    lda cr_blink,x
    beq :+
    dec cr_blink,x
:   jsr fly
    jsr project_flyer
@end:
    lda cr_index
    clc
    adc #32
    sta cr_index
    cmp #96
    bcc @next
    rts

; Try a new waypoint in a seven-block radius. Reject solid cells.
spawn_flyer:
    lda cr_ticks
    clc
    adc cr_index
    adc cr_index
    adc #7
    and #255
    asl
    tay
    tax
    lda f:$c50000,x
    asl
    asl
    clc
    adc player_x
    ldx cr_index
    sta cr_x,x
    sta try_x
    tyx
    lda f:$c50200,x
    asl
    asl
    clc
    adc player_y
    ldx cr_index
    sta cr_y,x
    sta try_y
    lda player_z
    clc
    adc #36
    sta cr_z,x
    sta cr_origin_z,x
    sta try_z
    jsr point_solid
    bcs :+
    jsr in_light
:   ldx cr_index
    bcc @start
    lda #40
    sta cr_wait,x
    rts
@start:
    stz cr_scare,x
    lda #2
    sta cr_hp,x
    rts

fly:
    lda cr_x,x
    sta try_x
    lda cr_y,x
    sta try_y
    lda cr_z,x
    sta try_z
    lda cr_night
    bne @chase
    lda cr_ticks
    lsr
    clc
    adc cr_index
    adc cr_index
    and #255
    asl
    tax
    lda f:$c50000,x
    jsr drift
    clc
    adc try_x
    sta try_x
    lda f:$c50200,x
    jsr drift
    clc
    adc try_y
    sta try_y
    txa
    asl
    asl
    and #$01fe
    tax
    lda f:$c50200,x
    cmp #$8000
    ror
    cmp #$8000
    ror
    ldx cr_index
    clc
    adc cr_origin_z,x
    sta try_z
    bra @test
@chase:
    lda cr_scare,x
    beq @step
    dec cr_scare,x
    rts
@step:
    lda player_x
    sec
    sbc try_x
    jsr approach
    clc
    adc try_x
    sta try_x
    lda player_y
    sec
    sbc try_y
    jsr approach
    clc
    adc try_y
    sta try_y
    lda player_z
    sec
    sbc try_z
    jsr approach
    clc
    adc try_z
    sta try_z
@test:
    jsr point_solid
    bcs :+
    jsr in_light
:   ldx cr_index
    bcs @end
    lda try_x
    sta cr_x,x
    lda try_y
    sta cr_y,x
    lda try_z
    sta cr_z,x
@end:
    rts

approach:
    bmi @neg
    cmp #64
    bcc @stop
    lda #3
    rts
@neg:
    cmp #$ffc0
    bcs @stop
    lda #$fffd
    rts
@stop:
    lda #0
    rts

drift:
    cmp #$8000
    bcs @neg
    cmp #110
    bcc @zero
    lda #2
    rts
@neg:
    cmp #$ff92
    bcs @zero
    lda #$fffe
    rts
@zero:
    lda #0
    rts

point_solid:
    lda try_x
    cmp #$4000
    bcs @solid
    and #$3f00
    lsr
    lsr
    lsr
    lsr
    sta test_cell
    lda try_y
    cmp #$4000
    bcs @solid
    and #$3f00
    asl
    asl
    ora test_cell
    sta test_cell
    lda try_z
    bmi @solid
    cmp #$1000
    bcs @open
    xba
    and #15
    ora test_cell
    tax
    lda f:WORLD,x
    and #255
    beq @open
    cmp #IT_WATER
    bne @solid
    lda submerged
    bne @open
@solid:
    sec
    rts
@open:
    clc
    rts

; Coordinates relative to the eye in sixteenths. A signed product
; table rotates them into forward and lateral camera coordinates.
.macro component src, pos, outval
    lda src,x
    sec
    sbc pos
    clc
    adc #$0800
    cmp #$1000
    jcs distant
    lsr
    lsr
    lsr
    lsr
    eor #$0080
    sta outval
.endmacro

.macro cosine rot,coord
    lda rot
    ora coord
    tax
    lda f:$e80000,x
    and #255
    cmp #128
    bcc :+
    ora #$ff00
:
.endmacro

project_flyer:
    ldx cr_index
    component cr_x,player_x,cr_dx
    component cr_y,player_y,cr_dy
    component cr_z,player_z,cr_dz
    lda cr_dx
    clc
    adc #18
    and #255
    cmp #36
    bcs @forward
    lda cr_dy
    clc
    adc #18
    and #255
    cmp #36
    bcs @forward
    lda cr_dz
    clc
    adc #16
    and #255
    cmp #32
    bcs @forward
    lda cr_night
    jeq distant
    jsr clear_sight
    jcs @end
    lda #2
    jsr take_damage
    jmp distant
@forward:
    lda angle
    xba
    sta cr_cos
    sec
    sbc #$4000
    sta cr_sin
    cosine cr_cos,cr_dx
    sta cr_scratch
    cosine cr_sin,cr_dy
    clc
    adc cr_scratch
    jmi @end_early
    cmp #12
    jcc @end_early
    sta cr_dist
    cosine cr_sin,cr_dx
    sta cr_scratch
    cosine cr_cos,cr_dy
    sec
    sbc cr_scratch
    jsr to_screen
    clc
    adc #128
    cmp #16
    jcc @end_early
    cmp #248
    jcs @end_early
    ldx cr_index
    sta cr_left,x
    lda cr_dz
    cmp #128
    bcc :+
    ora #$ff00
:   eor #$ffff
    inc a
    jsr to_screen
    pha
    lda pitch
    and #255
    asl
    tax
    pla
    clc
    adc f:$c51b00,x
    cmp #12
    jcc @end_early
    cmp #205
    jcs @end_early
    ldx cr_index
    sta cr_top,x
    jsr clear_sight
    jcs @end_early
    ldx cr_index
    inc cr_visible,x
    inc cr_visible_n
    lda cr_dist
    sta cr_size,x
    cmp #68
    bcs @end
    cmp cr_near
    bcs @end
    lda cr_left,x
    sec
    sbc #108
    cmp #40
    bcs @end
    lda cr_top,x
    sec
    sbc #92
    cmp #40
    bcs @end
    lda cr_dist
    sta cr_near
    txa
    inc a
    sta mob_target
@end:
@end_early:
    rts

distant:
    ldx cr_index
    stz cr_hp,x
    lda #108
    sta cr_wait,x
    rts

; A = signed lateral or vertical displacement. The screen focal length
; includes Mode 7 magnification. SNES multiplication and division use
; the same result registers, so wait the full hardware latency.
to_screen:
    sta cr_sign
    bpl :+
    eor #$ffff
    inc a
:   byte_a
    sta $4202
    lda #144
    sta $4203
    word_a
    nop
    nop
    nop
    lda $4216
    sta $4204
    byte_a
    lda cr_dist
    sta $4206
    word_a
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    lda $4214
    bit cr_sign
    bpl :+
    eor #$ffff
    inc a
:   rts

; March from the eye to the billboard centre. Terrain has priority.
clear_sight:
    lda player_x
    sta try_x
    lda player_y
    sta try_y
    lda player_z
    sta try_z
    .repeat 3,i
        lda cr_dx+i*2
        cmp #128
        bcc :+
        ora #$ff00
        sta cr_dx+i*2
:
    .endrepeat
    ldy #15
@march:
    lda try_x
    clc
    adc cr_dx
    sta try_x
    lda try_y
    clc
    adc cr_dy
    sta try_y
    lda try_z
    clc
    adc cr_dz
    sta try_z
    jsr point_solid
    bcs @wall
    dey
    bne @march
    clc
@wall:
    rts

draw_flock:
    lda cr_visible_n
    jeq @done
    stz cr_index
@creature:
    ldx cr_index
    lda cr_visible,x
    jeq @next
    lda cr_blink,x
    bit #2
    jne @next
    lda cr_index
    lsr
    clc
    adc #33*4
    tay
    lda cr_ticks
    clc
    adc cr_index
    lsr
    lsr
    lsr
    and #1
    asl
    ora #$3d00
    sta cr_sprite
    lda submerged
    beq :+
    lda cr_sprite
    clc
    adc #230
    bra @small
:   lda cr_night
    beq :+
    lda cr_sprite
    clc
    adc #$0204
    sta cr_sprite
:   lda cr_size,x
    cmp #53
    bcc @large
    lda cr_sprite
    clc
    adc #192
@small:
    sta OAM+2,y
    lda cr_top,x
    xba
    ora cr_left,x
    sec
    sbc #$0808
    sta OAM,y
    bra @next
@large:
    lda cr_sprite
    and #$ff00
    sta cr_frame
    lda cr_sprite
    and #255
    asl
    clc
    adc #128
    ora cr_frame
    sta OAM+2,y
    inc a
    inc a
    sta OAM+6,y
    clc
    adc #30
    sta OAM+10,y
    inc a
    inc a
    sta OAM+14,y
    lda cr_top,x
    xba
    ora cr_left,x
    ; Both coordinate bytes subtract a half-width here.
    sec
    sbc #$1010
    sta OAM,y
    clc
    adc #16
    sta OAM+4,y
    clc
    adc #$1000
    sta OAM+12,y
    sec
    sbc #16
    sta OAM+8,y
@next:
    lda cr_index
    clc
    adc #32
    sta cr_index
    cmp #96
    jcc @creature
@done:
    rts

; A berry befriends a finch. Gloomwings drop glow salt when driven off.
feed:
    lda cr_night
    bne @done
    lda selected
    asl
    tax
    lda belt,x
    cmp #IT_BERRY
    bne @done
    ldx mob_target
    dex
    lda bag+IT_BERRY*2
    ora creative
    beq @done
    lda creative
    bne :+
    dec bag+IT_BERRY*2
:   stz cr_hp,x
    stz cr_visible,x
    lda #400
    sta cr_wait,x
    lda #IT_SALT
    ldy #1
    jsr collect
    inc save_due
    sec
    rts
@done:
    clc
    rts

repel:
    lda cooldown
    bne @end
    stz mine_time
    lda #S_SWIPE
    sta sfx
    lda #12
    sta swing
    lda #20
    sta cooldown
    ldx mob_target
    dex
    lda cr_night
    beq @flee
    lda #55
    sta cr_scare,x
    lda #12
    sta cr_blink,x
    lda pick_level
    bne @defeated
    dec cr_hp,x
    bne @end
@defeated:
    phx
    lda #IT_SALT
    ldy #1
    jsr collect
    inc save_due
    plx
@flee:
    stz cr_hp,x
    stz cr_visible,x
    lda #340
    sta cr_wait,x
@end:
    rts
