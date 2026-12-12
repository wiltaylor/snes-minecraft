; The field book switches to a native 256x224 Mode 1 tile layer.
; Map images occupy the upper quarter of VRAM, outside the renderer.
.a8
.i16
init_menu:
    ldx #$6000
    stx $2116
    lda #1
    sta $4300
    lda #$18
    sta $4301
    ldx #$c000
    stx $4302
    lda #$c2
    sta $4304
    ldx #$3000
    stx $4305
    lda #1
    sta $420b
    rts

menu_vblank:
    lda menu_ready
    beq @wait
    stz menu_ready
    stz $420c
    lda in_menu
    bne @map
    inc in_menu
    lda #1
    sta $2105
    lda #$78
    sta $2107
    lda #6
    sta $210b
    stz $210d
    stz $210d
    lda #$ff
    sta $210e
    sta $210e
    stz $2121
    stz $4300
    lda #$22
    sta $4301
    ldx #$f000
    stx $4302
    lda #$c2
    sta $4304
    ldx #256
    stx $4305
    lda #1
    sta $420b
@map:
    ldx #$7800
    stx $2116
    lda #1
    sta $4300
    lda #$18
    sta $4301
    ldx #MENU_MAP
    stx $4302
    stz $4304
    ldx #1792
    stx $4305
    lda #1
    sta $420b
    jsr push_oam
    lda #$0f
    sta $2100
@wait:
    rts

resume_world:
    stz in_menu
    lda #7
    sta $2105
    jsr load_light
    jsr push_oam
    rts

.a16
open_pack:
    lda #SC_PACK
    bra open_book
open_craft:
    lda #SC_CRAFT
open_book:
    stz build_timer
    stz descent
    sta scene
    stz status
    stz menu_ready
    stz key_delay
    jsr find_stations
    jmp draw_menu

close_menu:
    inc changed
    inc save_due
    stz status
    stz scene
    stz mine_time
    stz menu_ready
    jsr hud
    rts

; D-pad repeats after a short delay. Actions always require a new press.
menu_tick:
    lda menu_ready
    jne @done
    lda pressed
    sta menu_keys
    beq @hold
    lda #18
    sta key_delay
    bra @respond
@hold:
    lda held
    and #$0f00
    jeq @done
    dec key_delay
    jpl @done
    sta menu_keys
    lda #5
    sta key_delay
@respond:
    lda menu_keys
    bit #JOY_B|JOY_SELECT|JOY_START
    jne close_menu
    stz status
    ldx scene
    cpx #SC_LOCKER
    bne :+
    jsr locker_input
    bra @draw
:   cpx #SC_PAUSE
    jeq pause_input
    cpx #SC_WIN
    bne :+
    bit #JOY_A
    jne close_menu
    rts
:   bit #JOY_L
    beq :+
    dec scene
    bne @draw
    lda #SC_NOTES
    sta scene
    bra @draw
:   bit #JOY_R
    beq :+
    inc scene
    lda scene
    cmp #SC_NOTES+1
    bcc @draw
    lda #SC_PACK
    sta scene
    bra @draw
:   lda scene
    cmp #SC_PACK
    bne :+
    jsr pack_input
    bra @draw
:   cmp #SC_CRAFT
    bne :+
    jsr craft_input
    bra @draw
:   cmp #SC_NOTES
    bne @draw
    lda menu_keys
    bit #JOY_LEFT|JOY_UP
    beq :+
    dec note_sel
    bpl @draw
    lda #10
    sta note_sel
    bra @draw
:   bit #JOY_RIGHT|JOY_DOWN|JOY_A
    beq @draw
    inc note_sel
    lda note_sel
    cmp #11
    bcc @draw
    stz note_sel
@draw:
    lda scene
    jne draw_menu
@done:
    rts

pack_input:
    lda menu_keys
    bit #JOY_X
    beq :+
    inc selected
    ldx selected
    cpx #6
    bcc :+
    stz selected
:   bit #JOY_A
    beq @dir
    ldx pack_sel
    lda pack_items,x
    and #255
    cmp #IT_COPPER
    beq @ingredient
    asl
    tax
    lda bag,x
    ora creative
    beq @empty
    txa
    lsr
    jsr equip
    jmp close_menu
@ingredient:
    lda #2
    sta status
    rts
@empty:
    lda #1
    sta status
    rts
@dir:
move_cursor:
    ldx pack_sel
    bit #JOY_LEFT
    beq :+
    dex
:   bit #JOY_RIGHT
    beq :+
    inx
:   bit #JOY_UP
    beq :+
    txa
    sec
    sbc #6
    tax
    lda menu_keys
:   bit #JOY_DOWN
    beq :+
    txa
    clc
    adc #6
    tax
:   txa
    bpl :+
    clc
    adc #PACK_SIZE
:   cmp #PACK_SIZE
    bcc :+
    sbc #PACK_SIZE
:   sta pack_sel
    rts

; Move an existing belt material to the selected slot, or replace it.
equip:
    pha
    ldx selected
    txa
    asl
    tay
    pla
    ldx #10
@scan:
    cmp belt,x
    beq @swap
    dex
    dex
    bpl @scan
    bra @done
@swap:
    pha
    lda belt,y
    sta belt,x
    pla
@done:
    sta belt,y
    rts

.macro menu_page bank
    ; A = template number. MVN also changes the data bank.
    xba
    asl
    asl
    asl
    tax
    ldy #MENU_MAP
    lda #1791
    phb
    .byte $54,$7e,bank
    plb
.endmacro

draw_menu:
    byte_a
    stz menu_ready
    jsr clear_objects
    word_a
    lda scene
    cmp #SC_PAUSE
    bne @check_win
    lda pause_sel
    menu_page $e5
    jsr pause_data
    jmp @done
@check_win:
    cmp #SC_WIN
    bne :+
    lda #5
    menu_page $e5
    jmp @done
:   cmp #SC_LOCKER
    bne @pack
    lda pack_sel
    cmp #32
    bcs :+
    menu_page $ed
    bra :++
:   sbc #32
    menu_page $ef
:   jsr draw_pack
    jmp @done
@pack:
    cmp #SC_PACK
    bne @craft
    lda pack_sel
    cmp #32
    bcs :+
    menu_page $e0
    bra :++
:   sbc #32
    menu_page $ec
:   jsr draw_pack
    bra @done
@craft:
    cmp #SC_CRAFT
    bne @chart
    lda craft_sel
    menu_page $e1
    jsr draw_craft
    bra @done
@chart:
    cmp #SC_CHART
    bne @notes
    lda #0
    menu_page $e2
    jsr draw_chart
    bra @done
@notes:
    lda note_sel
    inc a
    menu_page $e2
@done:
    inc menu_ready
    rts

item_quantity:
    ldx creative
    beq quantity
    lda #$1400+108
    sta MENU_MAP,y
    inc a
    sta MENU_MAP+2,y
    rts

; A = 0..99, Y = byte offset in MENU_MAP, X and A are destroyed.
quantity:
    asl
    tax
    lda f:$c24c00,x
    and #255
    sec
    sbc #224
    cmp #26
    bne :+
    lda #0
:   ora menu_tmp3
    sta MENU_MAP,y
    lda f:$c24c01,x
    and #255
    sec
    sbc #224
    ora menu_tmp3
    sta MENU_MAP+2,y
    rts

draw_pack:
    stz menu_index
@next:
    lda menu_index
    asl
    tax
    lda pack_count_pos,x
    tay
    ldx menu_index
    lda pack_items,x
    and #255
    asl
    tax
    lda #$1800
    sta menu_tmp3
    lda scene
    cmp #SC_LOCKER
    bne @bag
    jsr stored_count
    beq :+
    sta menu_tmp
    lda #$1400
    sta menu_tmp3
    lda menu_tmp
:   jsr quantity
    bra @advance
@bag:
    lda bag,x
    beq :+
    stz menu_tmp3
:   jsr item_quantity
@advance:
    inc menu_index
    lda menu_index
    cmp #PACK_SIZE
    bcc @next
    ldx pack_sel
    lda pack_items,x
    and #255
    asl
    tax
    ldy #7*64+28*2
    stz menu_tmp3
    lda bag,x
    jsr item_quantity
    lda scene
    cmp #SC_LOCKER
    bne @belt
    jsr locker_info
    bra @cursor
@belt:
    lda selected
    clc
    adc #17+$1400
    sta MENU_MAP+16*64+28*2
    lda selected
    asl
    tax
    lda belt,x
    ldy #18*64+24*2
    jsr menu_icon
@cursor:
    lda pack_sel
    asl
    tax
    lda pack_cursor,x
    sta OAM+4
    clc
    adc #8
    sta OAM+8
    clc
    adc #$0800
    sta OAM+16
    sec
    sbc #8
    sta OAM+12
    lda #$31e0
    sta OAM+6
    lda #$71e0
    sta OAM+10
    lda #$b1e0
    sta OAM+14
    lda #$f1e0
    sta OAM+18
    lda status
    beq @done
    cmp #1
    bne :+
    ldx #.loword(txt_none)
    bra @hint
:   ldx #.loword(txt_metal)
@hint:
    ldy #21*64+21*2
    lda #$1000
    jsr label
@done:
    rts
txt_none: .asciiz " NO STOCK"
txt_metal: .asciiz "USE CRAFT"

pack_count_pos:
    .repeat PACK_SIZE,i
        .word (6+(i/6)*3)*64 + (2+(i .mod 6)*3)*2
    .endrepeat
pack_cursor:
    .repeat PACK_SIZE,i
        .word (32+24*(i/6))*256 + (12+24*(i .mod 6))
    .endrepeat

menu_icon:
    pha
    asl
    tax
    lda f:$c24200,x
    xba
    and #6
    xba
    asl
    sta menu_tmp
    pla
    asl
    asl
    clc
    adc #128
    ora menu_tmp
    sta MENU_MAP,y
    inc a
    sta MENU_MAP+2,y
    inc a
    sta MENU_MAP+64,y
    inc a
    sta MENU_MAP+66,y
    rts

; X = address of ASCIIZ string in bank 0, Y = byte offset, A = palette.
label:
    sta menu_tmp3
:   lda a:0,x
    and #$ff
    beq @done
    sec
    sbc #32
    ora menu_tmp3
    sta MENU_MAP,y
    inx
    iny
    iny
    bra :-
@done:
    rts
