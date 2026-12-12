.include "audio.inc"

; DSP packet IDs in tools/sound.py.
S_UI       = 1
S_ACCEPT   = 2
S_CHIP     = 3
S_WOOD     = 4
S_DIRT     = 5
S_JUMP     = 6
S_HURT     = 7
S_SPLASH   = 8
S_PLACE    = 9
S_STEP     = 10
S_PICKUP   = 11
S_CRAFT    = 12
S_BEACON   = 13
S_ERROR    = 14
S_EAT      = 15
S_SWIPE    = 16
S_SILENCE  = 17
S_UNMUTE   = 18

; Boot the SPC700 through its IPL. The warm path is used when returning
; to the title without a hardware reset. A missing sound CPU must not
; block play (some development emulators do not emulate it).
.a8
.i16
init_audio:
    word_a
    ldx #0
@ready:
    lda $2141
    cmp #$4c43
    beq @running
    lda $2140
    cmp #$bbaa
    beq @transfer
    dex
    bne @ready
    jmp @silent
@transfer:
    lda #$0200
    sta $2142
    lda #$01cc
    sta $2140
    byte_a
    ldy #0
:   cmp $2140
    beq @send
    dey
    bne :-
    bra @silent
@send:
    ldx #0
@byte:
    lda f:$e70000,x
    sta $2141
    txa
    sta $2140
    ldy #0
@poll:
    cmp $2140
    beq @ack
    dey
    bne @poll
    bra @silent
@ack:
    inx
    cpx #APU_SIZE
    bcc @byte
    stz $2141
    ldx #$0200
    stx $2142
    lda #1                   ; image is padded, so the last token was $ff
    sta $2140
    word_a
    ldx #0
:   lda $2141
    cmp #$4c43
    beq @running
    dex
    bne :-
@silent:
    byte_a
    rts
.a16
@running:
    lda #1
    sta audio_active
    lda #$ffff
    sta music_base
    byte_a
    lda $2140
    sta audio_token
    rts

; No per-note handshaking in VBlank. One event may update any number
; of DSP channels, and gameplay never waits for a sound effect.
audio_step:
    word_a
    lda audio_active
    jeq @return
    lda audio_token
    and #255
    byte_a
    cmp $2140
    bne @skip
    word_a
    lda sound_mode
    cmp last_sound
    beq @mode
    sta last_sound
    lda #S_UNMUTE
    sta pending_unmute
    lda #S_SILENCE
    jmp @effect
@mode:
    lda pending_unmute
    beq :+
    stz pending_unmute
    jmp @effect
:   lda sound_mode
    cmp #2
    bne @fx
    stz sfx
    jmp @return
@fx:
    lda sfx
    beq @song
    stz sfx
    bra @effect
@skip:
    rts
.a16
@song:
    lda sound_mode
    bne @return
    lda scene
    cmp #SC_TITLE
    bne :+
    lda #$0400
    ldy #10
    bra @select
:   lda clock_time
    cmp #$3800
    bcc @night
    cmp #$c000
    bcs @night
    lda #$0800
    ldy #13
    bra @select
@night:
    lda #$0c00
    ldy #16
@select:
    cmp music_base
    beq :+
    sta music_base
    sta music_pos
    stz beat_delay
:   dec beat_delay
    bpl @return
    sty beat_delay
    ldx music_pos
    lda f:$e60000,x
    cmp #$ffff
    bne @play
    ldx music_base
    lda f:$e60000,x
@play:
    inx
    inx
    stx music_pos
    bra @post
@effect:
    asl
    tax
    lda f:$e60000,x
@post:
    cmp #0
    beq @return
    sta $2141
    byte_a
    inc audio_token
    lda audio_token
    sta $2140
    rts
@return:
    byte_a
    rts
