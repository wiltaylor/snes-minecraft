; Cast a 3D ray through the centre of the camera. Parameter t is
; distance along camera forward in units of 1/128 block. Crossing
; exactly one cell face per step also identifies the placement face.
.a16
.i16
.macro aim_axis pos, direction, coord, delta, next, step
    .local negative, setup, no_motion, done
    lda pos
    xba
    and #$00ff
    sta coord
    lda direction
    beq no_motion
    bmi negative
    tax
    lda #1
    sta step
    lda pos
    and #255
    eor #255
    inc a
    bra setup
negative:
    eor #$ffff
    inc a
    tax
    lda #$ffff
    sta step
    lda pos
    and #255
setup:
    asl
    asl
    asl
    asl
    asl
    asl
    sta $4204
    txa
    byte_a
    sta $4206
    word_a
    lda #$4000
    pha
    pla
    nop
    nop
    ldy $4214
    sty next
    sta $4204
    txa
    byte_a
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
    sta delta
    bra done
no_motion:
    lda #$7fff
    sta next
done:
.endmacro

aim:
    stz hit_item
    lda #$ffff
    sta build_addr
    sta hit_addr
    sta hit_range
    lda angle
    asl
    tax
    lda f:$c50000,x
    cmp #$8000
    ror
    sta aim_dx
    lda f:$c50200,x
    cmp #$8000
    ror
    sta aim_dy
    lda pitch
    and #255
    asl
    tax
    lda f:$c51400,x
    sta aim_dz
    lda f:$c51600,x
    sta aim_limit
    aim_axis player_x,aim_dx,aim_cx,aim_dx,aim_tx,aim_ix
    aim_axis player_y,aim_dy,aim_cy,aim_dy,aim_ty,aim_iy
    aim_axis player_z,aim_dz,aim_cz,aim_dz,aim_tz,aim_iz
@step:
    lda aim_tx
    cmp aim_ty
    bcs @y
    cmp aim_tz
    bcs @z
    cmp aim_limit
    jcs @done
    sta hit_range
    adc aim_dx
    sta aim_tx
    lda aim_cx
    clc
    adc aim_ix
    cmp #64
    bcs @done
    sta aim_cx
    bra @read
@y: lda aim_ty
    cmp aim_tz
    bcs @z
    cmp aim_limit
    bcs @done
    sta hit_range
    adc aim_dy
    sta aim_ty
    lda aim_cy
    clc
    adc aim_iy
    cmp #64
    bcs @done
    sta aim_cy
    bra @read
@z: lda aim_tz
    cmp aim_limit
    bcs @done
    sta hit_range
    adc aim_dz
    sta aim_tz
    lda aim_cz
    clc
    adc aim_iz
    bmi @done
    sta aim_cz
@read:
    lda aim_cz
    cmp #16
    jcs @step
    lda aim_cx
    asl
    asl
    asl
    asl
    ora aim_cz
    sta hit_addr
    lda aim_cy
    xba
    asl
    asl
    ora hit_addr
    sta hit_addr
    tax
    lda f:WORLD,x
    and #255
    beq @air
    cmp #IT_WATER
    bne @hit
    ldy submerged
    beq @hit
@air:
    stx build_addr
    jmp @step
@hit:
    sta hit_item
@done:
    rts

; A = material, X = world address. Rebuild only the affected column.
edit:
    ; Water above a mined cube fills the new hole. Removing water
    ; itself always leaves an air pocket, even in a deep column.
    cmp #0
    bne @write
    txa
    and #15
    cmp #15
    beq @dry
    lda f:WORLD,x
    and #255
    cmp #IT_WATER
    beq @dry
    lda f:WORLD+1,x
    and #255
    cmp #IT_WATER
    beq @write
@dry:
    lda #0
@write:
    jsr edit_light
    inc save_due
    byte_a
    sta f:WORLD,x
    word_a
    jsr disturb_sand
    txa
    and #$fff0
    tax
    jsr cache_column
    inc changed
    rts

; A = item, Y = amount. Saturate stacks instead of wrapping at 100.
give:
    sta give_item
    sty give_count
    asl
    tax
    tya
    clc
    adc bag,x
    cmp #100
    bcc :+
    lda #99
:   sta bag,x
    rts

start_items:
    ldx #0
:   lda initial_belt,x
    sta belt,x
    inx
    inx
    cpx #12
    bcc :-
    lda #IT_BOARD
    ldy #12
    jsr give
    lda #IT_SOIL
    ldy #8
    jsr give
    lda #IT_LAMP
    ldy #3
    jsr give
    lda #IT_BERRY
    ldy #3
    jsr give
    lda #IT_SAPLING
    ldy #2
    jsr give
    lda #IT_CAMP
    ldy #1
    jsr give
    lda #10
    sta health
    rts
initial_belt:
    .word IT_BOARD,IT_SOIL,IT_LAMP,IT_CAMP,IT_SAPLING,IT_BERRY

interact:
    lda pickup_time
    beq :+
    dec pickup_time
:   lda dust_time
    beq :+
    dec dust_time
:   lda sampling
    beq @regular
    ; Release both buttons before treating either as a new command.
    lda held
    bit #JOY_X|JOY_Y
    bne @timers
    stz sampling
@regular:
    lda held
    bit #JOY_X
    beq @release
    lda descent
    cmp #8
    bcs @timers
    lda flight
    ora swimming
    bne @hold
    lda descent
    bne @timers
@hold:
    inc descent
    bra @timers
@release:
    lda descent
    beq @timers
    stz descent
    cmp #8
    bcs @timers
    jsr cycle_belt
@timers:
    lda cooldown
    beq :+
    dec cooldown
:   lda swing
    beq :+
    dec swing
:   lda message_time
    beq :+
    dec message_time
:   lda sampling
    bne @done
    lda held
    bit #JOY_Y
    beq @build
    stz build_timer
    bit #JOY_X
    beq @strike
    lda pressed
    bit #JOY_Y
    beq @strike
    lda running
    ora diving
    bne @strike
    jmp sample_block
@strike:
    jmp mine
@build:
    stz mine_time
    bit #JOY_A
    bne @using
    stz build_timer
    rts
@using:
    lda pressed
    bit #JOY_A
    beq @repeat
    lda held
    bit #JOY_X
    jeq use_target
    lda #8
    sta descent
    jmp place
@repeat:
    lda build_timer
    beq @done
    dec build_timer
    jeq place
@done:
    rts

cycle_belt:
    lda #S_UI
    sta sfx
    lda selected
    inc a
    cmp #6
    bcc :+
    lda #0
:   sta selected
    inc changed
    rts

; Copy a targeted material to the current belt slot. In Voyage the
; material must already be in the bag. Never remove the sampled block.
sample_block:
    inc sampling
    stz mine_time
    stz descent
    stz pickup_time
    ldx hit_item
    beq @miss
    cpx #IT_CACHE
    beq @fixed
    cpx #IT_WATER
    beq @drop
    lda item_time,x
    and #255
    beq @fixed
@drop:
    lda item_drop,x
    and #255
    asl
    tax
    lda bag,x
    ora creative
    beq @empty
    txa
    lsr
    jsr equip
    lda #S_UI
    sta sfx
    stz message_time
    inc save_due
    inc changed
    rts
@miss:
    lda #26
    jmp notify
@fixed:
    lda #1
    jmp notify
@empty:
    lda #4
    jmp notify

mine:
    lda mob_target
    jne repel
    lda cooldown
    jne @done
    lda hit_item
    bne :+
    stz mine_time
    lda pressed
    bit #JOY_Y
    jeq @done
    lda #26
    jmp notify
:
    cmp #IT_WATER
    bne :+
    lda creative
    jne @break
    lda selected
    asl
    tax
    lda belt,x
    cmp #IT_GLASS
    bne @glass
    lda bag+IT_GLASS*2
    jne @break
@glass:
    lda #25
    jmp @hint
:   tax
    lda item_time,x
    and #$ff
    jeq @hard
    sta mine_total
    lda item_tier,x
    and #$ff
    cmp pick_level
    beq @can
    bcc @can
    lda creative
    jeq @weak
@can:
    lda hit_addr
    cmp mine_addr
    beq :+
    sta mine_addr
    stz mine_time
:   lda swing
    bne :+
    lda #12
    sta swing
    sta dust_time
    ldx hit_item
    lda f:$c24780,x
    and #255
    ora #$3000
    sta dust_sprite
    lda hit_item
    cmp #IT_LOG
    beq @wood
    cmp #IT_BOARD
    beq @wood
    cmp #IT_STONE
    beq @chip
    cmp #IT_ORE
    bcc @soft
@chip:
    lda #S_CHIP
    bra @sound
@wood:
    lda #S_WOOD
    bra @sound
@soft:
    lda #S_DIRT
@sound:
    sta sfx
:   lda creative
    bne @break
    lda mine_time
    sec
    adc pick_level
    sta mine_time
    cmp mine_total
    bcc @done
@break:
    lda hit_item
    cmp #IT_CACHE
    bne :+
    stz mine_time
    jmp open_cargo
:   lda creative
    bne @release
    ldx hit_item
    lda item_drop,x
    and #255
    asl
    tax
    lda bag,x
    cmp #99
    bcc @release
    stz mine_time
    lda #22
    jmp notify
@release:
    lda hit_item
    cmp #IT_SPROUT
    beq @plant
    cmp #IT_SAPLING
    bne @device
@plant:
    jsr uproot
@device:
    jsr release_device
    bcc :+
    stz mine_time
    rts
:   lda #0
    ldx hit_addr
    jsr edit
    ldx hit_item
    lda item_drop,x
    and #255
    ldy #1
    jsr collect
    jsr aim
    lda #8
    sta cooldown
    stz mine_time
@done:
    rts
@hard:
    lda #1
    bra @hint
@weak:
    lda #2
@hint:
    jsr notify
@miss:
    stz mine_time
    rts

place:
    lda selected
    asl
    tax
    lda belt,x
    asl
    tax
    lda bag,x
    ora creative
    jeq @empty
    txa
    lsr
    cmp #IT_BERRY
    jeq @eat
    cmp #IT_LENS
    bne :+
    lda #37
    jmp notify
:   cmp #IT_COPPER
    jeq @empty
    pha
    lda hit_item
    beq @invalid
    ldx build_addr
    cpx #$ffff
    beq @invalid
    ; Reject the proposed cube if it would trap the player.
    jsr overlaps_player
    bcs @invalid
    pla
    cmp #IT_SPROUT
    beq @plant
    cmp #IT_SAPLING
    bne @allowed
@plant:
    pha
    lda f:WORLD-1,x
    and #255
    cmp #IT_GRASS
    beq :+
    cmp #IT_SOIL
    bne @soil
:   pla
    pha
    jsr sow
    pla
    bcs @cancel
    bra @use
@soil:
    pla
    lda #15
    jmp notify
@invalid:
    pla
    lda #3
    jmp notify
@allowed:
    cmp #IT_GATE
    bne @link
    jsr place_gate
    bcs @cancel
    lda #IT_GATE
    bra @use
@link:
    cmp #IT_WAY
    bne @place
    jsr register_way
    bcs @cancel
    lda #IT_WAY
@place:
    pha
    ldx build_addr
    jsr edit
    pla
    bra @use
@cancel:
    rts
@eat:
    lda health
    cmp #10
    bcc :+
    lda #61
    jmp notify
:   inc save_due
    lda #19
    jsr notify
    lda health
    clc
    adc #4
    cmp #10
    bcc :+
    lda #10
:   sta health
    lda #IT_BERRY
@use:
    ldx #S_EAT
    cmp #IT_BERRY
    beq :+
    ldx #14
    stx build_timer
    stz message_time
    ldx #S_PLACE
:   stx sfx
    asl
    tax
    lda creative
    bne :+
    dec bag,x
:   lda #12
    sta swing
    jsr aim
    rts
@empty:
    lda #4
notify:
    sta message
    lda #90
    sta message_time
    rts

; Carry set when X (a voxel address) overlaps the player's body.
overlaps_player:
    txa
    and #15
    xba
    clc
    adc #$ff
    cmp feet
    bcc @free
    txa
    and #15
    xba
    sec
    sbc feet
    bmi @xy
    cmp #BODY
    bcs @free
@xy:
    txa
    and #$03f0
    asl
    asl
    asl
    asl
    clc
    adc #$80
    sec
    sbc player_x
    clc
    adc #RADIUS+127
    cmp #(RADIUS+128)*2-1
    bcs @free
    txa
    and #$fc00
    lsr
    lsr
    clc
    adc #$80
    sec
    sbc player_y
    clc
    adc #RADIUS+127
    cmp #(RADIUS+128)*2-1
    bcs @free
    sec
    rts
@free:
    clc
    rts
