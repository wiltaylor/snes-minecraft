; Light is sampled in four vertical bands. Each column holds a byte-sized
; count so overlapping lamps can be removed in any order. Near the
; source a tile gets two units and the next storey gets one.
; Even filling the entire world with lamps cannot overflow a byte.
; 37 cells per band + 13 inner cells + 13 from adjacent bands, all
; weighted by four heights, gives a maximum of 252.
; Scratch in each processor's own direct page, outside cache_column.
lc_unit  = $12
lc_band  = $14
lc_x     = $1a
lc_y     = $1c
lc_spill = $1e

.a16
.i16
; SA-1 builds the overlay from the authoritative voxel data on load.
rebuild_lights:
    lda #0
    ldx #$3ffe
:   sta f:LIGHTS,x
    dex
    dex
    bpl :-
    ldx #0
    byte_a
@voxel:
    lda f:WORLD,x
    cmp #IT_LAMP
    beq @light
    cmp #IT_BEACON
    bne @next
@light:
    word_a
    lda #1
    jsr adjust_light
    byte_a
@next:
    inx
    bne @voxel
    word_a
    rtl

; The console updates just the affected footprint on a block edit.
; Input A = material, X = voxel. Preserves both registers.
edit_light:
    pha
    lda f:WORLD,x
    and #255
    cmp #IT_LAMP
    beq @remove
    cmp #IT_BEACON
    bne @insert
@remove:
    lda #$ffff
    jsr adjust_light
@insert:
    pla
    cmp #IT_LAMP
    beq @add
    cmp #IT_BEACON
    bne @out
@add:
    pha
    lda #1
    jsr adjust_light
    pla
@out:
    rts

; Input A = +1 or -1, X = voxel. Skip offsets outside the map.
.macro add_unit
    byte_a
    lda f:LIGHTS,x
    clc
    adc lc_unit
    sta f:LIGHTS,x
    word_a
.endmacro

adjust_light:
    phx
    phy
    sta lc_unit
    txa
    and #12
    xba
    asl
    asl
    asl
    sta lc_band
    txa
    and #2
    bne :+
    lda #$e000
    bra :++
:   lda #$2000
:   clc
    adc lc_band
    sta lc_spill
    txa
    lsr
    lsr
    lsr
    pha
    and #$7e
    sta lc_x
    pla
    and #$1f80
    sta lc_y
    ldy #0
@point:
    lda light_deltas,y
    clc
    adc lc_x
    cmp #128
    bcs @next
    sta $16
    lda light_deltas+2,y
    clc
    adc lc_y
    cmp #$2000
    bcs @next
    ora $16
    sta $16
    ora lc_band
    lsr
    tax
    add_unit
    lda light_deltas+4,y
    beq @next
    add_unit
    lda lc_spill
    cmp #$8000
    bcs @next
    ora $16
    lsr
    tax
    add_unit
@next:
    tya
    clc
    adc #6
    tay
    cpy #(light_end-light_deltas)
    bcc @point
    ply
    plx
    rts

light_deltas:
    .repeat 7, j
        .repeat 7, i
            .if ((i-3)*(i-3)+(j-3)*(j-3)) <= 12
                .word ((i-3)*2) & $ffff, ((j-3)*128) & $ffff
                .word ((i-3)*(i-3)+(j-3)*(j-3)) <= 4
            .endif
        .endrepeat
    .endrepeat
light_end:

; Carry set if a night creature's candidate position is in lamplight.
; point_solid already checked the bounds and calculated test_cell.
in_light:
    lda cr_night
    beq @open
    lda try_z
    cmp #$1000
    bcs @open
    and #$0c00
    asl
    asl
    asl
    sta $16
    lda test_cell
    lsr
    lsr
    lsr
    ora $16
    lsr
    tax
    lda f:LIGHTS,x
    and #255
    beq @open
    sec
    rts
@open:
    clc
    rts
