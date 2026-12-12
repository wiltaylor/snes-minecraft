; Holding X on the water releases the surface buoyancy. Tapping X
; still changes the belt. B swims upward even under an overhang.
.a16
.i16
enter_water:
    lda #1
    sta diving
    stz jump_buffer
    stz b_window
    stz on_ground
    lda #BREATH_MAX
    sta breath
    lda #S_SPLASH
    sta sfx
swim:
    stz velocity
    lda held
    bit #JOY_B
    beq @down
    lda #20
    sta velocity
    rts
@down:
    bit #JOY_X
    beq @end
    lda descent
    cmp #8
    bcc @end
    lda #$fff0
    sta velocity
@end:
    rts

; Test the entire body with liquid made solid again. This catches
; the edge of a pool as well as a head breaking through the surface.
water_status:
    stz diving
    lda feet
    sta try_z
    lda player_x
    sta try_x
    lda player_y
    sta try_y
    jsr blocked
    bcs @wet
    jsr fresh_air
    jmp environment
@wet:
    inc diving
    inc swimming
    lda feet
    clc
    adc #EYE
    cmp player_z
    beq :+
    sta player_z
    inc moved
:   xba
    and #255
    cmp #16
    bcs fresh_air
    ora at_feet
    tax
    lda f:WORLD,x
    and #255
    cmp #IT_WATER
    bne fresh_air
    lda submerged
    bne @below
    inc submerged
    inc light_dirty
    inc changed
    jsr init_flock
@below:
    lda creative
    bne @return
    lda breath
    beq @hurt
    dec breath
@return:
    rts
@hurt:
    lda #2
    jmp take_damage

fresh_air:
    lda #BREATH_MAX
    sta breath
    lda submerged
    beq @return
    stz submerged
    inc light_dirty
    inc changed
    jsr init_flock
    lda #S_SPLASH
    sta sfx
@return:
    rts

draw_air:
    lda submerged
    beq @done
    lda creative
    bne @done
    .repeat 5,i
        lda #$0308+21*256+i*12
        sta OAM+(45+i)*4
        ldx #$31e2
        lda breath
        cmp #BREATH_MAX/5*i+1
        bcs :+
        ldx #$31e4
:       stx OAM+2+(45+i)*4
    .endrepeat
@done:
    rts
