.a16
.i16
; Use one sample per four-by-four region. Resolve the top visible
; material so hollow hills and the sea aren't plotted as cave floors.
draw_chart:
    stz menu_tmp
    ldy #5*64+2*2
@row:
    lda #16
    sta menu_index
@sample:
    lda menu_tmp
    clc
    adc #$082f
    tax
:   lda f:WORLD,x
    and #255
    bne @color
    dex
    txa
    and #$000f
    bne :-
    lda #IT_CORE
@color:
    cmp #IT_WATER
    bne :+
    lda #(320+4)+$c00
    bra @tile
:   cmp #IT_SAND
    bne :+
    lda #(320+7)+$c00
    bra @tile
:   cmp #IT_LEAF
    bne :+
    lda #(320+2)+$800
    bra @tile
:   txa
    and #$f
    cmp #7
    bcc @meadow
    clc
    adc #(320+1)+$c00
    bra @tile
@meadow:
    lda #(320+1)+$800
@tile:
    sta MENU_MAP,y
    iny
    iny
    lda menu_tmp
    clc
    adc #64
    sta menu_tmp
    dec menu_index
    bne @sample
    tya
    clc
    adc #32
    tay
    lda menu_tmp
    clc
    adc #$0c00
    sta menu_tmp
    jcc @row
    ; Overlay the three ancient sites, home and the player.
    .macro mark_site east, south
        lda f:WORLD+(south*1024)+(east*16)+8
        and #255
        ldx #$100a
        cmp #IT_BEACON
        bne :+
        ldx #$140a
:       stx MENU_MAP+(5+south/4)*64+(2+east/4)*2
    .endmacro
    mark_site 42,31
    mark_site 13,14
    mark_site 21,51
    lda home_x
    ldx home_y
    jsr locate
    lda #62
    sta MENU_MAP,y
    lda player_x
    ldx player_y
    jsr locate
    lda #$140b
    sta MENU_MAP,y
    lda lit_count
    clc
    adc #16
    sta MENU_MAP+7*64+25*2
    ldy #22*64+4*2
    lda #$1400
    sta menu_tmp3
    lda player_x
    xba
    and #63
    jsr quantity
    ldy #22*64+11*2
    lda player_y
    xba
    and #63
    jsr quantity
    ldy #22*64+23*2
    lda feet
    xba
    and #31
    jsr quantity
    lda WORLD_SEED
    ldy #19*64+23*2
    .repeat 4
        pha
        and #15
        tax
        lda digits,x
        and #255
        sec
        sbc #32
        sta MENU_MAP,y
        dey
        dey
        pla
        lsr
        lsr
        lsr
        lsr
    .endrepeat
    rts

locate:
    xba
    and #$3c
    lsr
    sta menu_tmp
    txa
    and #$3c00
    lsr
    lsr
    lsr
    lsr
    clc
    adc menu_tmp
    adc #5*64+2*2
    tay
    rts
digits:
    .byte "0123456789ABCDEF"
