; A plant keeps its world address and a count of 64-frame ticks.
; Never grow into an occupied cell, or across the island boundary.
.a16
.i16
sow:
    stx plant_cell
    sta plant_kind
    ldx #0
@search:
    lda PLANTS,x
    beq @found
    cmp plant_cell
    beq @found
    inx
    inx
    inx
    inx
    cpx #256
    bcc @search
    lda #62
    jsr notify
    sec
    rts
@found:
    lda plant_cell
    sta PLANTS,x
    lda #38
    ldy plant_kind
    cpy #IT_SPROUT
    beq :+
    lda #64
:   sta PLANTS+2,x
    lda plant_kind
    ldx plant_cell
    jsr edit
    clc
    rts

; Mining a seedling cancels its timer even if a new one is planted
; at the same address before the next garden tick.
uproot:
    ldx #0
@find:
    lda PLANTS,x
    cmp hit_addr
    beq @remove
    inx
    inx
    inx
    inx
    cpx #256
    bcc @find
    rts
@remove:
    stz PLANTS,x
    stz PLANTS+2,x
    rts

tick_plants:
    lda plant_index
    clc
    adc #4
    and #$00fc
    sta plant_index
    tax
    lda PLANTS,x
    beq @out
    dec PLANTS+2,x
    bne @out
    sta plant_cell
    stz PLANTS,x
    tax
    lda f:WORLD-1,x
    and #255
    cmp #IT_GRASS
    beq :+
    cmp #IT_SOIL
    bne @out
:   lda f:WORLD,x
    and #255
    cmp #IT_SAPLING
    beq @tree
    cmp #IT_SPROUT
    bne @out
    lda #IT_BUSH
    jmp edit
@tree:
    jsr room_for_tree
    bcc @retry
    ldx plant_cell
    lda #IT_LOG*257
    sta f:WORLD,x
    lda #IT_LOG | IT_LEAF*$100
    sta f:WORLD+2,x
    lda #IT_LEAF*257
    sta f:WORLD+4,x
    ldy #16
@canopy:
    lda offsets,y
    clc
    adc plant_cell
    tax
    lda #IT_LEAF*257
    sta f:WORLD+3,x
    txa
    and #$fff0
    tax
    phy
    jsr cache_column
    ply
    dey
    dey
    bpl @canopy
    inc changed
    inc save_due
@out:
    rts
@retry:
    ldx plant_index
    lda plant_cell
    sta PLANTS,x
    lda #8
    sta PLANTS+2,x
    rts

room_for_tree:
    lda plant_cell
    and #15
    cmp #11
    bcs @no
    lda plant_cell
    cmp #1024
    bcc @no
    cmp #$fc00
    bcs @no
    and #$03f0
    beq @no
    cmp #$3f0
    beq @no
    ldx plant_cell
    lda f:WORLD+1,x
    bne @no
    lda f:WORLD+5,x
    and #255
    bne @no
    ldy #16
@probe:
    lda offsets,y
    clc
    adc plant_cell
    tax
    and #$fff0
    cmp at_feet
    beq @no
    lda f:WORLD+3,x
    bne @no
    dey
    dey
    bpl @probe
    sec
    rts
@no:
    clc
    rts
offsets:
    .word $fbf0,$fc00,$fc10,$fff0,0,16,1008,1024,1040
