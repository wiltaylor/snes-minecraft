.a16
.i16
open_pause:
    stz hide_hud
    lda #SC_PAUSE
    sta scene
    stz pause_sel
    stz status
    jmp draw_menu

pause_input:
    lda menu_keys
    bit #JOY_X
    beq :+
    inc hide_hud
    jmp close_menu
:   bit #JOY_UP
    beq :+
    dec pause_sel
    bpl @draw
    lda #4
    sta pause_sel
    bra @draw
:   bit #JOY_DOWN
    beq :+
    inc pause_sel
    lda pause_sel
    cmp #5
    bcc @draw
    stz pause_sel
    bra @draw
:   bit #JOY_A
    beq @draw
    lda pause_sel
    jeq close_menu
    cmp #1
    beq @notes
    cmp #2
    beq @save
    cmp #3
    beq @sound
    jsr save_game
    byte_a
    stz $4200
    stz $420c
    lda #$80
    sta $2100
    jmp reset
.a16
@notes:
    lda #1
    sta note_sel
    lda #SC_NOTES
    jmp open_book
@save:
    jsr save_game
    lda #18
    jsr notify
    jmp close_menu
@sound:
    inc sound_mode
    lda sound_mode
    cmp #3
    bcc @draw
    stz sound_mode
@draw:
    jmp draw_menu

pause_data:
    lda #$1400
    sta menu_tmp3
    lda day_count
    inc a
    cmp #100
    bcc :+
    lda #99
:   ldy #20*64+9*2
    jsr quantity
    lda lit_count
    clc
    adc #16+$1400
    sta MENU_MAP+20*64+24*2
    lda pick_level
    asl
    tax
    lda pick_names,x
    tax
    lda #$1400
    ldy #22*64+11*2
    jsr label
    lda armor
    beq :+
    ldx #.loword(coat)
    ldy #22*64+18*2
    lda #$1000
    jsr label
:   lda boots
    beq :+
    ldx #.loword(shoes)
    ldy #22*64+23*2
    lda #$1000
    jsr label
:   lda creative
    beq :+
    ldx #.loword(free_name)
    ldy #4*64+9*2
    lda #$1400
    jsr label
:   lda sound_mode
    asl
    tax
    lda audio_names,x
    tax
    lda #$1400
    ldy #14*64+16*2
    jmp label
pick_names:
    .word starter,copper_pick,amber_pick
starter:     .asciiz "FLINT"
copper_pick: .asciiz "COPPER"
amber_pick:  .asciiz "AMBER"
coat:        .asciiz "COAT"
shoes:       .asciiz "BOOTS"
audio_names: .word music_and_fx,fx_only,mute
music_and_fx:.asciiz "ALL"
fx_only:     .asciiz "FX ONLY"
mute:        .asciiz "MUTED"
free_name:   .asciiz " FREE BUILD  "

victory:
    jsr save_game
    lda #SC_WIN
    sta scene
    jmp draw_menu
