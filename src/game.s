EYE     = $0180
BODY    = $01b0
RADIUS  = $32
.a8
.i16
init_game:
    jsr load_land
    word_a
    jsr start_items
    lda #28
    ldx creative
    beq :+
    lda #41
:   sta message
    lda #190
    sta message_time
    lda #(-9 & $ffff)
    sta pitch
    lda #$6000
    sta clock_time
    jsr update_clock
    lda #$2080
    sta player_x
    sta player_y
    sta home_x
    sta home_y
    lda #$0600
    sta home_z
    sta feet
    clc
    adc #EYE
    sta player_z
    lda #1
    sta grounded
    lda cabin_start
    beq :+
    jsr install_cabin
:   byte_a
    rts

update_game:
:   lda $4212
    and #1
    bne :-
    word_a
    lda $4218
    sta held
    eor previous
    and held
    sta pressed
    beq :+
    ldx scene
    beq :+
    and #JOY_A|JOY_START
    beq @move
    lda #S_ACCEPT
    bra @ui
@move:
    lda #S_UI
@ui:
    sta sfx
:   lda held
    sta previous
    stz moved
    lda scene
    beq :+
    cmp #SC_TITLE
    bne @in_game
    jsr title_input
    byte_a
    rts
.a16
@in_game:
    jsr menu_tick
    byte_a
    rts
.a16
:   lda pressed
    bit #JOY_START
    beq @book
    jsr open_pause
    byte_a
    rts
.a16
@book:
    bit #JOY_SELECT
    beq :+
    jsr open_pack
    byte_a
    rts
.a16
:   jsr control
    jsr physics
    jsr tick_sand
    jsr tick_pulse
    jsr wildlife
    jsr aim
    jsr interact
    lda scene
    bne @menu
    jsr footstep
    jsr tick_plants
    jsr update_clock
    jsr hud
    lda frame
    and #$007f
    beq @save
    lda save_due
    beq @menu
@save:
    jsr save_game
@menu:
    byte_a
    rts

.a16
control:
    stz running
    lda held
    ldx flight
    bne @rotate
    ldx swimming
    bne @rotate
    bit #JOY_X
    beq @rotate
    bit #JOY_UP|JOY_DOWN|JOY_LEFT|JOY_RIGHT
    beq @rotate
    inc running
    ldx #8
    stx descent
    bra @look
@rotate:
    bit #JOY_LEFT
    beq :+
    dec angle
    inc moved
:   bit #JOY_RIGHT
    beq :+
    inc angle
    inc moved
:
@look:
    and #JOY_L|JOY_R
    beq @aimed
    cmp #JOY_L|JOY_R
    bne :+
    ldx pitch
    beq @aimed
    inc moved
    stz pitch
    bra @aimed
:   bit #JOY_L
    bne @up
    lda pitch
    cmp #(-96 & $ffff)
    beq @aimed
    dec pitch
    inc moved
    bra @aimed
@up:
    lda pitch
    cmp #76
    beq @aimed
    inc pitch
    inc moved
@aimed:
    lda angle
    and #255
    sta angle
    lda held
    ldx running
    beq @walk
    xba
    and #15
    tax
    lda run_direction,x
    and #255
    cmp #255
    beq @done
    clc
    adc angle
    and #255
    bra @direction
@walk:
    bit #JOY_UP|JOY_DOWN
    beq @done
    lda held
    bit #JOY_DOWN
    beq :+
    lda angle
    eor #128
    bra :++
:   lda angle
:
@direction:
    asl
    tax
    lda f:$c50000,x
    jsr walk_speed
    sta move_x
    lda f:$c50200,x
    jsr walk_speed
    sta move_y
    lda player_x
    sta try_x
    lda player_y
    sta try_y
    lda feet
    sta try_z
    lda move_x
    beq @north
    clc
    adc try_x
    sta try_x
    jsr blocked
    bcs :+
    lda try_x
    sta player_x
    inc moved
:   lda player_x
    sta try_x
@north:
    lda move_y
    beq @done
    clc
    adc try_y
    sta try_y
    jsr blocked
    bcs @done
    lda try_y
    sta player_y
    inc moved
@done:
    rts

; With X down the pad maps to directions relative to the camera.
; 255 cancels contradictory pairs of directions.
run_direction:
    .byte 255,64,192,255,128,96,160,128,0,32,224,0,255,64,192,255

walk_speed:
    cmp #$8000
    bcc :+
    eor #$ffff
    inc a
    jsr @positive
    eor #$ffff
    inc a
    rts
:
@positive:
    ldy running
    beq :+
    sta menu_tmp
    lsr
    clc
    adc menu_tmp
:   clc
    adc #8
    lsr
    lsr
    lsr
    lsr
    ldy swimming
    beq :+
    lsr
:   rts

; Axis-aligned four-corner collision, tested separately for each axis.
; Carry means the candidate position overlaps at least one solid voxel.
blocked:
    lda try_x
    cmp #RADIUS
    bcc @yes
    cmp #$4000-RADIUS
    bcs @yes
    sec
    sbc #RADIUS
    and #$3f00
    lsr
    lsr
    lsr
    lsr
    sta clip_min_x
    lda try_x
    clc
    adc #RADIUS
    and #$3f00
    lsr
    lsr
    lsr
    lsr
    sta clip_max_x
    lda try_y
    cmp #RADIUS
    bcc @yes
    cmp #$4000-RADIUS
    bcs @yes
    sec
    sbc #RADIUS
    and #$3f00
    asl
    asl
    sta clip_min_y
    lda try_y
    clc
    adc #RADIUS
    and #$3f00
    asl
    asl
    sta clip_max_y
    lda try_z
    bmi @yes
    cmp #$1000
    bcs @above
    xba
    and #255
    sta test_z
    lda try_z
    clc
    adc #BODY-1
    xba
    and #255
    cmp #16
    bcc :+
    lda #15
:   sta test_count
    lda clip_min_y
    jsr blocked_row
    bcs @yes
    lda clip_max_y
    cmp clip_min_y
    bne blocked_row
@above:
    clc
    rts
@yes:
    sec
    rts

blocked_row:
    sta test_y
    ora clip_min_x
    jsr blocked_column
    bcs @yes
    lda clip_min_x
    cmp clip_max_x
    beq @no
    lda test_y
    ora clip_max_x
    bra blocked_column
@yes:
    sec
    rts
@no:
    clc
    rts

blocked_column:
    ora test_z
    tax
    ldy test_z
@cell:
    lda f:WORLD,x
    and #255
    beq @pass
    cmp #IT_WATER
    bne @yes
    lda diving
    beq @yes
@pass:
    inx
    iny
    cpy test_count
    bcc @cell
    beq @cell
    clc
    rts
@yes:
    sec
    rts

physics:
    jsr start_jump
    lda velocity
    sta impact_vy
    clc
    adc feet
    sta try_z
    lda player_x
    sta try_x
    lda player_y
    sta try_y
    stz grounded
    jsr blocked
    bcc @moved
    lda velocity
    bpl @head
    lda try_z
    and #$ff00
    clc
    adc #256
    sta try_z
    inc grounded
@head:
    stz velocity
    lda grounded
    beq @same
@moved:
    lda try_z
    cmp #$1400
    bcc :+
    stz velocity
    lda #$1400
:   cmp feet
    beq @same
    sta feet
    inc moved
@same:
    jmp environment

footstep:
    lda moved
    beq @end
    lda grounded
    beq @end
    lda sfx
    bne @end
    lda frame
    and #$001f
    bne @end
    lda #S_STEP
    ldx swimming
    beq :+
    lda #S_SPLASH
:   sta sfx
@end:
    rts
