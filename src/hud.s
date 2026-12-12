; Object slots 0..63 are 16x16, slots 64..127 are 8x8. A fixed size
; layout lets us update the entire toolbar without touching high OAM.
.a8
.i16
init_hud:
    lda #2                      ; OBJ characters at VRAM word $4000
    sta $2101
    ldx #$4000
    stx $2116
    lda #1
    sta $4300
    lda #$18
    sta $4301
    ldx #$8000
    stx $4302
    lda #$c2
    sta $4304
    ldx #$4000
    stx $4305
    lda #1
    sta $420b
    word_a
    lda #$aaaa
    ldx #14
:   sta OAM+512,x
    dex
    dex
    bpl :-
    byte_a
    jsr clear_objects
    jsr push_oam
    rts

clear_objects:
    lda #$e0
    .repeat 128,i
        sta OAM+1+i*4
    .endrepeat
    rts

push_oam:
    stz oam_ready
    stz $2102
    stz $2103
    stz $4300
    lda #4
    sta $4301
    ldx #OAM
    stx $4302
    stz $4304
    ldx #544
    stx $4305
    lda #1
    sta $420b
    rts

.a16
.macro object slot, left, top, tile, attr
    lda #(left + (top)*256)
    sta OAM+(slot)*4
    lda #(tile + (attr)*256)
    sta OAM+2+(slot)*4
.endmacro

hud:
    byte_a
    stz oam_ready
    jsr clear_objects
    word_a
    lda hide_hud
    bne @actors
    object 0,121,104,166,$30
    lda hit_item
    ora mob_target
    beq :+
    lda #$30a8
    sta OAM+2
:   jsr draw_belt
    jsr draw_stats
    jsr draw_air
    jsr draw_tool
    jsr draw_message
    jsr draw_progress
    jsr draw_dust
@actors:
    jsr draw_flock
    byte_a
    inc oam_ready
    word_a
    rts

draw_belt:
    stz hud_idx
    lda #12
    sta hud_x
@slot:
    ldx hud_idx
    txa
    lsr
    tax
    lda belt,x
    asl
    tax
    lda f:$c24200,x
    ldy hud_idx
    sta OAM+11*4+2,y
    lda hud_x
    ora #$bc00
    sta OAM+11*4,y
    lda bag,x
    asl
    tax
    lda f:$c24c00,x
    ldx creative
    beq :+
    lda #$ebea
:   sta hud_value
    lda hud_idx
    asl
    tax
    lda hud_x
    ora #$cc00
    sta OAM+64*4,x
    clc
    adc #8
    sta OAM+65*4,x
    lda hud_value
    and #255
    ora #$3000
    sta OAM+64*4+2,x
    lda hud_value
    xba
    and #255
    ora #$3000
    sta OAM+65*4+2,x
    tya
    lsr
    lsr
    cmp selected
    bne @next
    lda hud_x
    clc
    adc #$b8fc
    sta OAM+4
    clc
    adc #8
    sta OAM+8
    clc
    adc #$0e00
    sta OAM+16
    sec
    sbc #8
    sta OAM+12
    lda #$30aa
    sta OAM+6
    lda #$70aa
    sta OAM+10
    lda #$b0aa
    sta OAM+14
    lda #$f0aa
    sta OAM+18
    lda hud_idx
    lsr
    tax
    lda belt,x
    asl
    asl
    asl
    asl
    sta hud_label
@next:
    lda hud_x
    clc
    adc #24
    sta hud_x
    lda hud_idx
    clc
    adc #4
    sta hud_idx
    cmp #24
    jcc @slot
    ldx hud_label
    lda #$b00c
    sta hud_x
    ldy #0
@label:
    lda hud_x
    sta OAM+76*4,y
    clc
    adc #6
    sta hud_x
    lda f:$c24401,x
    and #$ff
    ora #$3000
    sta OAM+76*4+2,y
    inx
    iny
    iny
    iny
    iny
    cpy #60
    bcc @label
    rts

draw_stats:
    lda #$0608
    sta hud_x
    lda health
    sta hud_value
    lda hurt_time
    beq @steady
    and #4
    beq @steady
    inc hud_x+1
@steady:
    ldx #0
@heart:
    lda hud_x
    sta OAM+5*4,x
    clc
    adc #14
    sta hud_x
    lda hud_value
    beq @empty
    cmp #1
    beq @half
    dec hud_value
    dec hud_value
    lda #$30a4
    bra @write
@half:
    dec hud_value
    lda #$30a2
    bra @write
@empty:
    lda #$30a0
@write:
    sta OAM+5*4+2,x
    inx
    inx
    inx
    inx
    cpx #20
    bcc @heart
    object 10,231,6,172,$30
    lda clock_time
    cmp #$3800
    bcc @moon
    cmp #$c000
    bcc @compass
@moon:
    lda #$30ae
    sta OAM+10*4+2
@compass:
    lda angle
    clc
    adc #32
    and #$c0
    lsr
    lsr
    lsr
    lsr
    lsr
    tax
    lda cardinal,x
    sta OAM+91*4+2
    lda #$0adc
    sta OAM+91*4
    rts
cardinal:
    .word $30c5,$30d3,$30d7,$30ce

; The hand uses two 4x4 object assemblies. A short arc and a separate
; striking pose make the contact frame coincide with the reticle.
draw_tool:
    ldx swing
    txa
    asl
    tax
    lda tool_position,x
    sta hud_x
    lda #$3900
    ldx swing
    cpx #4
    bcc :+
    cpx #9
    bcs :+
    lda #$3908
:   sta hud_value
    ldx #0
@row:
    .repeat 4,i
        lda hud_x
        clc
        adc #(16*i)
        sta OAM+(17+i)*4,x
        lda hud_value
        clc
        adc #(2*i)
        sta OAM+(17+i)*4+2,x
    .endrepeat
    lda hud_value
    clc
    adc #32
    sta hud_value
    lda hud_x
    clc
    adc #$1000
    sta hud_x
    txa
    clc
    adc #16
    tax
    cmp #64
    bcc @row
    rts
tool_position:
    .word $a0c0,$a0bf,$a3bd,$a5ba,$a7b4,$a4af,$a0ac
    .word $a1aa,$a2ac,$a2b1,$a1b8,$a0be,$9ec0

; One message at a time. Feedback for an action takes precedence
; over a hint on the block under the crosshair.
draw_message:
    lda hit_addr
    cmp inspect_addr
    beq @still
    sta inspect_addr
    stz inspect_time
@still:
    lda inspect_time
    cmp #18
    bcs :+
    inc inspect_time
:
    lda message_time
    beq @loot
    lda message
    cmp #28
    bne @show
@loot:
    lda pickup_time
    beq @hint
    lda creative
    bne @hint
    lda pickup_count
    xba
    lsr
    lsr
    ora collection
    bra @show
@hint:
    lda mob_target
    beq @block
    lda cr_night
    beq :+
    lda #36
    bra @show
:   lda selected
    asl
    tax
    lda belt,x
    cmp #IT_BERRY
    bne @block
    lda #35
    ldx submerged
    beq @show
    lda #63
    bra @show
@block:
    ldx hit_item
    bne :+
    lda standing_way
    beq :+
    lda #50
    bra @show
:   lda f:$c247c0,x
    and #255
    bne @show
    lda swimming
    beq :+
    ldx diving
    bne :+
    ldx flight
    bne :+
    lda #27
    bra @show
:   lda message_time
    beq @inspect
    lda message
    bra @show
@inspect:
    lda hit_item
    beq @done
    ldx inspect_time
    cpx #18
    bcc @done
    ora #$100
@show:
    asl
    asl
    asl
    asl
    asl
    tax
    lda f:$c25000,x
    and #255
    beq @done
    sta hud_y
    asl
    clc
    adc hud_y
    sta hud_value
    lda #$2080
    sec
    sbc hud_value
    sta hud_x
    ldy #0
@char:
    lda f:$c25001,x
    and #$ff
    cmp #192
    beq :+
    ora #$3000
    sta OAM+92*4+2,y
    lda hud_x
    sta OAM+92*4,y
:   lda hud_x
    clc
    adc #6
    sta hud_x
    inx
    iny
    iny
    iny
    iny
    dec hud_y
    bne @char
@done:
    rts

draw_progress:
    lda mine_time
    beq @end
    asl
    asl
    asl
    asl
    sta $4204
    lda mine_total
    byte_a
    sta $4206
    word_a
    lda #$7b70
    sta hud_x
    ldx #0
    nop
    nop
    nop
    nop
    lda $4214
@part:
    cmp #4
    bcc @partial
    sec
    sbc #4
    sta hud_value
    lda #4
    bra @write
@partial:
    stz hud_value
@write:
    clc
    adc #$30fb
    sta OAM+116*4+2,x
    lda hud_x
    sta OAM+116*4,x
    clc
    adc #8
    sta hud_x
    inx
    inx
    inx
    inx
    lda hud_value
    cpx #16
    bcc @part
@end:
    rts


draw_dust:
    lda dust_time
    beq @out
    asl
    asl
    asl
    tax
    .repeat 4,i
        lda f:$c24e00+i*2,x
        sta OAM+(120+i)*4
        lda dust_sprite
        sta OAM+(120+i)*4+2
    .endrepeat
@out:
    rts
