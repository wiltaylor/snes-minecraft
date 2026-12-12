; SA-1 island construction. Use different displacements in a wrapping
; noise field for relief, caverns, flora and veins. Each 8.8 coordinate
; here is an index into the field, unrelated to player position.
geo_pos   = $00
geo_idx   = $02
geo_off   = $04
geo_style = $06
geo_seed  = $08
geo_shape = $0a
geo_temp  = $0c
geo_flora = $0e
geo_trees = $10
geo_level = $12

.a8
.i16
new_land:
    word_a
    lda WORLD_SEED
    xba
    eor #$983b
    sta geo_seed
    lda WORLD_SEED
    and #15
    xba
    asl
    asl
    asl
    asl
    sta geo_shape
    stz geo_pos
    stz geo_idx
    stz geo_off
    stz geo_trees
@column:
    ldx geo_off
    lda f:$c70000,x
    and #$ff
    beq @natural
    .repeat 8,i
        lda f:$c70000+i*2,x
        sta f:WORLD+i*2,x
    .endrepeat
    jmp @next
@natural:
    lda geo_pos
    clc
    adc WORLD_SEED
    tax
    lda f:$d60000,x
    and #$ff
    sta geo_temp
    and #7
    sta geo_level
    lda geo_idx
    ora geo_shape
    tax
    lda f:$d80000,x
    and #$7f
    sta geo_style
    and #$0f
    clc
    adc geo_level
    sta geo_level
    lda geo_style
    and #$60
    lsr
    sta geo_style
    lda geo_temp
    and #8
    asl
    asl
    asl
    ora geo_style
    sta geo_style
    lda geo_temp
    lsr
    lsr
    lsr
    lsr
    ora geo_style
    sta geo_style
    lda geo_pos
    clc
    adc geo_seed
    tax
    lda f:$d60000,x
    and #$f0
    sta geo_flora
    cmp #$30
    bcs :+
    lda geo_style
    ora #$80
    sta geo_style
:   lda geo_style
    xba
    sta geo_temp
    lda geo_level
    asl
    asl
    asl
    asl
    ora geo_temp
    tax
    ldy geo_off
    ; Long indexed addressing on the 65816 only accepts X. Use DBR
    ; for the destination and leave the source as a long address.
    phb
    byte_a
    lda #$40
    pha
    plb
    word_a
    .repeat 8,i
        lda f:$d70000+i*2,x
        sta a:0+i*2,y
    .endrepeat
    plb
    lda geo_flora
    cmp #$30
    bne @next
    lda geo_level
    cmp #6
    bcc @next
    cmp #9
    bcs @next
    lda geo_trees
    cmp #400
    bcs @next
    tax
    lda geo_off
    ora geo_level
    sta a:$0400,x
    inc geo_trees
    inc geo_trees
@next:
    lda geo_off
    clc
    adc #16
    sta geo_off
    inc geo_idx
    lda geo_idx
    and #$01ff
    bne :+
    inc LAND_PROGRESS
:
    inc geo_pos
    lda geo_pos
    and #$0040
    jeq @column
    lda geo_pos
    clc
    adc #192
    sta geo_pos
    cmp #$4000
    jcc @column

    ; Plant cedars only on grass, away from the protected landmarks.
@tree:
    lda geo_trees
    beq @finish
    dec a
    dec a
    sta geo_trees
    tax
    lda a:$0400,x
    tax
    ; Keep every branch of the canopy inside the world.
    cmp #$0400
    bcc @tree
    cmp #$fc00
    bcs @tree
    and #$03f0
    beq @tree
    cmp #$03f0
    beq @tree
    lda f:WORLD-1,x
    cmp #IT_GRASS
    bne @tree
    lda f:WORLD+1,x
    ora f:WORLD+3,x
    ora f:WORLD+5,x
    bne @tree
    jsr plant_cedar
    bra @tree
@finish:
    byte_a
    rts

; X = root (air above turf). These sites are inside the island edge.
.a16
plant_cedar:
    lda #IT_LOG*257
    sta f:WORLD,x
    lda #IT_LOG | IT_LEAF*$100
    sta f:WORLD+2,x
    lda #IT_LEAF*257
    sta f:WORLD+4,x
    .repeat 3,i
        .repeat 3,j
            .if (i<>1) .or (j<>1)
                sta f:WORLD+3+(i-1)*16+(j-1)*1024,x
            .endif
        .endrepeat
    .endrepeat
    rts
