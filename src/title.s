; Mode 3 title. BG1 uses 896 unique 8-bit characters. BG2 has the
; 4-bit lettering in the remaining space, with priority over the art.
.a8
.i16
show_title:
    word_a
    lda #SC_TITLE
    sta scene
    lda #$5ca7
    sta title_seed
    jsr probe_save
    lda has_save
    eor #1
    sta title_row
    jsr title_map
    byte_a
    lda #3
    sta $2105
    lda #$7c
    sta $2107
    lda #$78
    sta $2108
    lda #$70
    sta $210b
    stz $210d
    stz $210d
    stz $210f
    stz $210f
    lda #$ff
    sta $210e
    sta $210e
    sta $2110
    sta $2110
    lda #3
    sta $212c
    lda #$80
    sta $2115
    stz $2116
    stz $2117
    lda #1
    sta $4300
    lda #$18
    sta $4301
    stz $4302
    stz $4303
    lda #$e3
    sta $4304
    ldx #$e800
    stx $4305
    lda #1
    sta $420b
    ldx #$7c00
    stx $2116
    ldx #$0800
    stx $4305
    lda #1
    sta $420b
    stz $2121
    stz $4300
    lda #$22
    sta $4301
    ldx #512
    stx $4305
    lda #1
    sta $420b
    rts

title_vblank:
    inc title_tick
    lda title_dirty
    beq @shine
    stz title_dirty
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
@shine:
    lda #240
    sta $2121
    stz $4300
    lda #$22
    sta $4301
    word_a
    lda title_tick
    and #$78
    asl
    asl
    ora #$f200
    sta $4302
    byte_a
    lda #$e3
    sta $4304
    ldx #32
    stx $4305
    lda #1
    sta $420b
    lda title_fade
    cmp #15
    bcs :+
    inc title_fade
:   lda title_fade
    sta $2100
    rts

.a16
title_input:
    lda pressed
    jeq @done
    ldx confirm
    beq @main
    bit #JOY_B
    beq :+
    stz confirm
    jmp title_map
:   bit #JOY_A
    jne begin_voyage
    rts
@main:
    stz cabin_start
    ldx title_row
    cpx #2
    bne @start
    bit #JOY_Y
    beq @start
    inc cabin_start
    bra @launch
@start:
    bit #JOY_A|JOY_START
    beq @choose
@launch:
    lda title_row
    jeq begin_voyage
    lda has_save
    jeq begin_voyage
    inc confirm
    jmp title_map
@choose:
    bit #JOY_UP
    beq @down
    lda title_row
    beq @wrap
    dec title_row
    bne @redraw
    lda has_save
    bne @redraw
@wrap:
    lda #2
    sta title_row
    bra @redraw
@down:
    bit #JOY_DOWN|JOY_SELECT
    beq @seed
    inc title_row
    lda title_row
    cmp #3
    bcc @redraw
    lda has_save
    eor #1
    sta title_row
    bra @redraw
@seed:
    ldx title_row
    beq @done
    bit #JOY_LEFT
    beq :+
    dec title_seed
:   bit #JOY_RIGHT
    beq :+
    inc title_seed
:   bit #JOY_L
    beq :+
    byte_a
    dec title_seed+1
    word_a
:   bit #JOY_R
    beq :+
    byte_a
    inc title_seed+1
    word_a
:   bit #JOY_X
    beq @redraw
    lda frame
    xba
    eor title_seed
    clc
    adc #$9e37
    sta title_seed
@redraw:
    jmp title_map
@done:
    rts

title_map:
    stz title_dirty
    lda has_save
    beq :+
    lda #3
:   clc
    adc title_row
    ldx confirm
    beq :+
    lda #6
:   menu_page $e4
    lda confirm
    bne @ready
    lda title_row
    beq @ready
    jsr title_seed_digits
@ready:
    inc title_dirty
    rts

title_seed_digits:
    lda title_seed
    ldy #24*64+19*2
    .repeat 4
        pha
        and #15
        tax
        lda digits,x
        and #255
        clc
        adc #$2800-32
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

begin_voyage:
    ; Keep the title art, palette animation and score running while the
    ; SA-1 generates the island and renders the first complete picture.
    stz title_dirty
    stz LAND_PROGRESS
    stz title_progress
    lda #7
    ldx title_row
    bne :+
    inc a
:   menu_page $e4
    jsr title_seed_digits
    inc title_dirty
    lda title_row
    bne @new
    jsr restore_game
    bra @common
@new:
    jsr new_profile
    lda title_seed
    sta WORLD_SEED
    lda title_row
    dec a
    sta creative
    byte_a
    jsr init_game
    word_a
    jsr save_game
@common:
    jsr environment
    jsr aim
    stz moved
    byte_a
    jsr request_picture
@wait:
    wai
    jsr audio_step
    lda RESULT
    beq @wait
    stz $4200
    stz $420c
    lda #$80
    sta $2100
    jsr init_display
    jsr init_hud
    jsr init_menu
    word_a
    stz frame
    stz last_time
    stz scene
    jsr hud
    byte_a
    jsr init_sky
    lda $4210
    lda #$81
    sta $4200
    word_a
    rts
