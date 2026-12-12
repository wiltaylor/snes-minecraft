.a16
.i16
; Detect stations within three blocks horizontally and two vertically.
find_stations:
    stz stations
    lda player_x
    xba
    and #63
    sec
    sbc #3
    sta menu_tmp
    lda player_y
    xba
    and #63
    sec
    sbc #3
    sta menu_tmp2
    lda feet
    xba
    and #$ff
    cmp #18
    bcc :+
    rts
:   clc
    adc #3
    cmp #16
    bcc :+
    lda #16
:   sta test_count
    lda feet
    xba
    and #$ff
    sec
    sbc #2
    bpl :+
    lda #0
:   sta menu_tmp3
    ; Clip the vertical interval before adding it to each column.
    ; Incrementing a world address beyond z=15 wraps into a neighbour.
    lda test_count
    sec
    sbc menu_tmp3
    sta test_count
    ldy #6
@row:
    tya
    clc
    adc menu_tmp2
    cmp #64
    bcs @advance
    xba
    asl
    asl
    ora menu_tmp3
    sta found
    lda #6
    sta menu_index
@cell:
    lda menu_index
    clc
    adc menu_tmp
    cmp #64
    bcs @next
    asl
    asl
    asl
    asl
    ora found
    tax
    phy
    ldy test_count
@z:
    lda f:WORLD,x
    and #255
    cmp #IT_BENCH
    bne :+
    lda #1
    tsb stations
    bra @skip
:   cmp #IT_KILN
    bne @skip
    lda #2
    tsb stations
@skip:
    inx
    dey
    bne @z
    ply
@next:
    dec menu_index
    bpl @cell
@advance:
    dey
    bpl @row
    rts

craft_input:
    lda menu_keys
    bit #JOY_A
    jne make_item
    ldx craft_sel
    bit #JOY_UP
    beq :+
    dex
:   bit #JOY_DOWN
    beq :+
    inx
:   bit #JOY_LEFT
    beq :+
    txa
    sec
    sbc #6
    tax
    lda menu_keys
:   bit #JOY_RIGHT
    beq :+
    txa
    clc
    adc #6
    tax
:   txa
    bpl :+
    clc
    adc #RECIPE_COUNT
:   cmp #RECIPE_COUNT
    bcc :+
    sbc #RECIPE_COUNT
:   sta craft_sel
    rts

; Recipe data are 16-byte records. Validate the entire list of inputs
; before making any changes to the player's bag.
recipe:
    lda craft_sel
    asl
    asl
    asl
    asl
    sta recipe_idx
    tax
    lda recipes+3,x
    and #255
    sta menu_index
    rts

check_craft:
    jsr recipe
    lda recipes,x
    and #255
    cmp #FIRST_UPGRADE
    bne :+
    ldy pick_level
    bne @owned
:   cmp #65
    bne :+
    ldy pick_level
    cpy #2
    bcs @owned
:   cmp #66
    bne :+
    ldy armor
    bne @owned
:   cmp #67
    bne :+
    ldy boots
    bne @owned
:   lda creative
    bne @ok
    lda recipes,x
    and #255
    cmp #ITEM_COUNT
    bcs @bench
    asl
    tay
    lda recipes+1,x
    and #255
    clc
    adc bag,y
    cmp #100
    bcs @full
@bench:
    lda recipes+2,x
    and #255
    beq @materials
    bit stations
    beq @station
@materials:
    lda recipes+4,x
    and #255
    asl
    tay
    lda recipes+5,x
    and #255
    cmp bag,y
    beq :+
    bcs @need
:   inx
    inx
    dec menu_index
    bne @materials
@ok:
    lda #0
    rts
@station:
    lda #1
    rts
@need:
    lda #2
    rts
@full:
    lda #5
    rts
@owned:
    lda #3
    rts

make_item:
    jsr check_craft
    beq :+
    sta status
    lda #S_ERROR
    sta sfx
    rts
:   jsr recipe
    lda creative
    bne @out
@take:
    lda recipes+4,x
    and #255
    asl
    tay
    lda recipes+5,x
    and #255
    sta menu_tmp
    lda bag,y
    sec
    sbc menu_tmp
    sta bag,y
    inx
    inx
    dec menu_index
    bne @take
@out:
    inc save_due
    lda #S_CRAFT
    sta sfx
    lda #4
    sta status
    ldx recipe_idx
    lda recipes+1,x
    and #255
    tay
    lda recipes,x
    and #255
    cmp #FIRST_UPGRADE
    bcs @special
    pha
    jsr give
    pla
    cmp #IT_COPPER
    beq @done
    jsr equip
@done:
    rts
@special:
    cmp #66
    bcs :+
    sec
    sbc #63
    sta pick_level
    rts
:   bne :+
    inc armor
    rts
:   cmp #67
    bne :+
    inc boots
    rts
:   jsr recall
    jmp close_menu

recall:
    stz diving
    jsr fresh_air
    lda home_x
    sta player_x
    lda home_y
    sta player_y
    lda home_z
    sta feet
    clc
    adc #EYE
    sta player_z
    stz velocity
    inc changed
    jmp stand_clear

draw_craft:
    jsr recipe
    ldy #10*64+19*2
@parts:
    phx
    lda recipes+4,x
    and #255
    asl
    tax
    lda #$1400
    sta menu_tmp3
    lda bag,x
    jsr item_quantity
    plx
    inx
    inx
    tya
    clc
    adc #3*64
    tay
    dec menu_index
    bne @parts
    lda status
    bne :+
    jsr check_craft
:   asl
    tax
    lda recipe_hints,x
    tax
    ldy #23*64+2*2
    lda #$1000
    jmp label

recipe_hints:
    .word can_make,no_station,no_parts,already_have,craft_ok,full_stack
can_make:     .asciiz "READY TO MAKE"
no_station:   .asciiz "STAND NEAR THIS STATION"
no_parts:     .asciiz "NEED MORE MATERIALS"
already_have: .asciiz "ALREADY EQUIPPED"
craft_ok:     .asciiz "CRAFTED"
full_stack:   .asciiz "STACK FULL"
