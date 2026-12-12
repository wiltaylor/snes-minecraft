.a16
.i16
; Address of the column beneath the player.
underfoot:
    lda player_x
    and #$3f00
    lsr
    lsr
    lsr
    lsr
    sta at_feet
    lda player_y
    and #$3f00
    asl
    asl
    ora at_feet
    sta at_feet
    rts

; A jump press is buffered for a few frames either side of a ledge.
; Free-build mode can toggle buoyant flight by tapping B twice.
start_jump:
    lda hurt_time
    beq :+
    dec hurt_time
:   lda diving
    jne swim
    lda swimming
    beq :+
    lda flight
    bne :+
    lda held
    bit #JOY_X
    beq :+
    lda descent
    cmp #8
    jcs enter_water
:   lda jump_buffer
    beq :+
    dec jump_buffer
:   lda b_window
    beq :+
    dec b_window
:   lda grounded
    beq @midair
    lda #5
    sta on_ground
    stz air_jump
    bra @press
@midair:
    lda on_ground
    beq @press
    dec on_ground
@press:
    lda pressed
    bit #JOY_B
    beq @move
    lda creative
    bne @builder
    lda lit_count
    cmp #3
    bne @jump
@builder:
    lda b_window
    beq @first
    stz b_window
    stz velocity
    lda flight
    eor #1
    sta flight
    beq @move
    stz jump_buffer
    bra @move
@first:
    lda #16
    sta b_window
@jump:
    lda #6
    sta jump_buffer
@move:
    lda flight
    beq @land
    stz velocity
    lda held
    bit #JOY_B
    beq @sink
    lda feet
    cmp #$1000
    bcs @hover
    lda #24
    sta velocity
    bra @hover
@sink:
    bit #JOY_X
    beq @hover
    lda descent
    cmp #8
    bcc @hover
    lda #$ffe8
    sta velocity
@hover:
    rts
@land:
    lda held
    bit #JOY_B
    beq @standing
    jsr by_ladder
    bcc @standing
    lda #19
    sta velocity
    stz jump_buffer
    rts
@standing:
    lda jump_buffer
    beq @gravity
    lda on_ground
    bne @jump_now
    lda boots
    beq @gravity
    lda air_jump
    bne @gravity
    inc air_jump
@jump_now:
    lda #S_JUMP
    sta sfx
    stz jump_buffer
    stz on_ground
    lda grounded
    beq @plain
    lda feet
    xba
    and #255
    dec a
    cmp #16
    bcs @plain
    ora at_feet
    tax
    lda f:WORLD,x
    and #255
    cmp #IT_SPRING
    bne @plain
    lda #84
    bra @launch
@plain:
    lda #51
@launch:
    sta velocity
@gravity:
    lda velocity
    cmp #$ffa0
    beq @done
    sec
    sbc #3
    sta velocity
@done:
    rts

by_ladder:
    jsr underfoot
    lda feet
    xba
    and #255
    cmp #16
    bcs @no
    ora at_feet
    tax
    and #$03f0
    beq @east
    lda f:WORLD-16,x
    and #255
    cmp #IT_LADDER
    beq @yes
@east:
    txa
    and #$03f0
    cmp #$03f0
    beq @north
    lda f:WORLD+16,x
    and #255
    cmp #IT_LADDER
    beq @yes
@north:
    cpx #1024
    bcc @south
    lda f:WORLD-1024,x
    and #255
    cmp #IT_LADDER
    beq @yes
@south:
    cpx #$fc00
    bcs @no
    lda f:WORLD+1024,x
    and #255
    cmp #IT_LADDER
    beq @yes
@no:
    clc
    rts
@yes:
    sec
    rts

; Tidal blocks support the player slightly below regular walking height.
; Falling into water negates impact damage.
environment:
    stz standing_way
    stz standing_pad
    stz swimming
    jsr underfoot
    lda diving
    jne water_status
    lda grounded
    beq @camera
    lda feet
    xba
    and #$ff
    dec a
    cmp #16
    bcs @camera
    ora at_feet
    tax
    lda f:WORLD,x
    and #255
    cmp #IT_WATER
    bne @impact
    inc swimming
    bra @camera
@impact:
    cmp #IT_WAY
    bne :+
    stx standing_way
:   cmp #IT_SPRING
    bne :+
    stx standing_pad
    bra @camera
:
    lda impact_vy
    bpl @camera
    cmp #$ffb4
    bcs @camera
    lda #3
    jsr take_damage
@camera:
    lda feet
    clc
    adc #EYE
    ldx swimming
    beq :+
    sec
    sbc #$60
:   cmp player_z
    beq :+
    sta player_z
    inc moved
:   rts

; A = damage in half hearts. Tent or initial landing is the respawn.
take_damage:
    ldx creative
    bne @return
    ldx hurt_time
    bne @return
    ldx armor
    beq :+
    inc a
    lsr
:   sta menu_tmp
    stz hide_hud
    lda #S_HURT
    sta sfx
    lda #75
    sta hurt_time
    lda health
    sec
    sbc menu_tmp
    bcc @lost
    beq @lost
    sta health
    inc save_due
@return:
    rts
@lost:
    jsr recall
    lda #10
    sta health
    inc save_due
    lda #180
    sta hurt_time
    lda #21
    jmp notify

; The roof test runs at render submission only. Caves use a darker set
; of materials, while a carried or nearby lamp keeps them readable.
camera_light:
    stz SHADOW
    stz HAND_LIGHT
    lda selected
    asl
    tax
    lda belt,x
    cmp #IT_LAMP
    bne :+
    lda bag+IT_LAMP*2
    ora creative
    beq :+
    inc HAND_LIGHT
:   lda clock_time
    cmp #$4000
    bcc @night
    cmp #$b000
    bcc :+
@night:
    lda #2
    sta SHADOW
:   lda submerged
    beq :+
    lda #2
    sta SHADOW
    rts
:   lda player_z
    xba
    and #255
    cmp #15
    bcs @end
    ora at_feet
    tax
@up:
    inx
    lda f:WORLD,x
    and #255
    beq @empty
    cmp #IT_LEAF
    beq @empty
    lda #1
    sta SHADOW
    rts
@empty:
    txa
    and #15
    cmp #15
    bcc @up
@end:
    rts

; Test the selected interaction before falling back to construction.
use_target:
    lda mob_target
    beq :+
    jsr feed
    bcc :+
    rts
:
    lda hit_item
    bne :+
    ldx standing_way
    beq :+
    stx hit_addr
    jmp travel
:   cmp #IT_GATE
    jeq toggle_gate
    cmp #IT_PANEL
    bcc :+
    cmp #IT_OPEN+1
    jcc toggle_gate
:
    cmp #IT_WAY
    jeq travel
    cmp #IT_LOCKER
    jeq open_locker
    cmp #IT_DIAL
    jeq turn_dial
    cmp #IT_GILT
    jeq send_pulse
    cmp #IT_CHARGED
    jeq send_pulse
    cmp #IT_LAMP
    jeq switch_lamp
    cmp #IT_DIM
    jeq switch_lamp
    cmp #IT_BENCH
    bne :+
    lda #7
    sta craft_sel
    jmp open_craft
:   cmp #IT_KILN
    bne :+
    lda #6
    sta craft_sel
    jmp open_craft
:   cmp #IT_BUSH
    bne @rest
    lda creative
    bne :+
    lda bag+IT_BERRY*2
    cmp #98
    bcc :+
    lda #22
    jmp notify
:   lda #IT_SPROUT
    ldx hit_addr
    jsr sow
    bcc :+
    rts
:   lda #IT_BERRY
    ldy #2
    jsr collect
    jmp aim
@rest:
    cmp #IT_CAMP
    bne @cargo
    lda player_x
    sta home_x
    lda player_y
    sta home_y
    lda feet
    sta home_z
    lda #S_BEACON
    sta sfx
    lda #$5000
    sta clock_time
    jsr init_flock
    inc day_count
    lda #10
    sta health
    inc save_due
    jmp notify
@cargo:
    cmp #IT_CACHE
    jeq open_cargo
    cmp #IT_SHRINE
    jeq light_beacon
    cmp #IT_BEACON
    bne :+
    lda #24
    jmp notify
:   jmp place

open_cargo:
    lda creative
    bne @open
    lda bag+IT_ORE*2
    cmp #98
    bcs @full
    lda bag+IT_STONE*2
    cmp #97
    bcs @full
    lda bag+IT_SALT*2
    cmp #98
    bcs @full
    lda bag+IT_BERRY*2
    cmp #98
    bcc @open
@full:
    lda #22
    jmp notify
@open:
    lda #0
    ldx hit_addr
    jsr edit
    lda #IT_ORE
    ldy #2
    jsr give
    lda #IT_STONE
    ldy #3
    jsr give
    lda #IT_SALT
    ldy #2
    jsr give
    lda #IT_BERRY
    ldy #2
    jsr collect
    jsr aim
    lda #14
    jmp notify

light_beacon:
    lda creative
    bne @light
    lda bag+IT_LENS*2
    bne :+
    lda #12
    jmp notify
:   dec bag+IT_LENS*2
@light:
    lda #S_BEACON
    sta sfx
    lda #IT_BEACON
    ldx hit_addr
    jsr edit
    inc lit_count
    lda #10
    sta health
    inc save_due
    lda lit_count
    cmp #3
    bcs @complete
    lda #11
    jmp notify
@complete:
    jmp victory

collect:
    sty pickup_count
    sta collection
    lda #S_PICKUP
    sta sfx
    lda #65
    sta pickup_time
    lda collection
    jmp give
