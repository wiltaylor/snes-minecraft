; Main CPU. On power-up the SA-1 is held in reset until its vector,
; I-RAM protection and initial camera have been set up.
frame       = $00
previous    = $02
held        = $04
pressed     = $06
dma_step    = $08
page        = $09
renders     = $0a
last_time   = $0c
render_time = $0e
sent        = $10
pending     = $11

.a8
.i8
reset:
    sei
    clc
    xce
    cld
    word_all
    ldx #$1fff
    txs
    lda #0
    tcd
    byte_a
    stz $4200
    stz $420b
    stz $420c
    lda #$80
    sta $2100
    lda #$20
    sta $2200
    lda #$ff
    sta $2229
    lda #$80
    sta $2226
    stz $2228
    stz $2224
    stz $2201
    word_a
    lda #sa_vector
    sta $2203
    lda #0
    ldx #$07fe
:   sta $3000,x
    dex
    dex
    bpl :-
    ldx #$1efe
:   sta $0000,x
    dex
    dex
    bpl :-
    byte_a
    stz $2101
    stz $2102
    stz $2103
    ldx #$2105
:   stz $0000,x
    inx
    cpx #$2134
    bcc :-
    lda #$80
    sta $2115
    stz $2116
    stz $2117
    lda #$30
    sta $2130
    stz $2131
    lda #$e0
    sta $2132

    stz $2200
    jsr init_audio
    jsr show_title
    lda $4210
    lda #$81
    sta $4200
@tick:
    wai
    jsr update_game
    jsr audio_step
    lda scene
    bne @tick
    jsr request_picture
    bra @tick
init_display:
    stz $2116
    stz $2117
    ; Upload both Mode 7 screen maps (low bytes) and zero the pixels.
    stz $4300
    lda #$18
    sta $4301
    ldx #$0000
    stx $4302
    lda #$c2
    sta $4304
    ldx #$4000
    stx $4305
    stz $2115
    lda #1
    sta $420b
    stz $2116
    stz $2117
    lda #$80
    sta $2115
    lda #8
    sta $4300
    lda #$19
    sta $4301
    ldx #.loword(zero)
    stx $4302
    stz $4304
    ldx #$4000
    stx $4305
    lda #1
    sta $420b
    stz $2121
    stz $4300
    lda #$22
    sta $4301
    ldx #$4000
    stx $4302
    lda #$c2
    sta $4304
    ldx #$0200
    stx $4305
    lda #1
    sta $420b
    lda #7
    sta $2105
    stz $211a
    stz $211b
    stz $211b
    lda #100
    sta $211c
    stz $211c
    lda #100
    sta $211d
    stz $211d
    stz $211e
    stz $211e
    stz $211f
    stz $211f
    stz $2120
    stz $2120
    stz $210d
    stz $210d
    lda #$ff
    sta $210e
    sta $210e
    lda #$11
    sta $212c
    rts
zero: .byte 0
trap:
    sei
    stp
sa_vector:
    jml sa_start

; Producer/consumer handoff. The second stage of each upload replaces
; the 80 tiles shared by both maps and switches maps on the same VBlank.
.a8
.i16
request_picture:
    lda sent
    beq @available
    cmp #1
    bne @return
    lda moved
    beq @return
    sta CANCEL
@return:
    rts
@available:
    lda moved
    bne @fast
    lda changed
    bne @full
    lda shown_detail
    cmp #1
    beq @return
@full:
    lda #1
    bra @camera
@fast:
    lda #2
@camera:
    sta QUALITY
    sta sent
    stz CANCEL
    stz changed
    word_a
    jsr camera_light
    lda submerged
    sta WATER_VIEW
    lda player_x
    sta CAMERA_X
    lda player_y
    sta CAMERA_Y
    lda player_z
    sta CAMERA_Z
    lda angle
    sta CAMERA_ANGLE
    lda pitch
    sta CAMERA_PITCH
    lda #$ffff
    ldx hide_hud
    bne :+
    ldx hit_item
    beq :+
    lda hit_addr
:   sta FOCUS
    lda frame
    sta last_time
    byte_a
    lda #1
    sta REQUEST
    rts

; Between ray casts, pan the overscan margin using the current input.
; This also keeps the centre of the view aligned to the aim direction.
scroll_view:
    word_a
    lda angle
    sec
    sbc shown_angle
    and #$00ff
    cmp #128
    bcc :+
    ora #$ff00
:   cmp #$8000
    bcc :+
    cmp #$fffc
    bcs @xok
    lda #$fffc
    bra @xok
:   cmp #5
    bcc @xok
    lda #4
@xok:
    asl
    asl
    clc
    adc #16
    byte_a
    sta $210d
    stz $210d
    word_a
    lda shown_pitch
    sec
    sbc pitch
    cmp #$8000
    bcc :+
    cmp #$fffc
    bcs @yok
    lda #$fffc
    bra @yok
:   cmp #5
    bcc @yok
    lda #4
@yok:
    asl
    clc
    adc #10
    byte_a
    clc
    adc page
    sta $210e
    stz $210e
    rts

vblank:
    php
    word_all
    pha
    phx
    phy
    phb
    phd
    phk
    plb
    lda #0
    tcd
    inc frame
    byte_a
    lda $4210
    lda scene
    beq :+
    cmp #SC_TITLE
    bne @book
    jsr title_vblank
    jmp @end
@book:
    jsr menu_vblank
    jmp @end
:   lda in_menu
    beq :+
    jsr resume_world
    jmp @scroll
:   lda dma_step
    bne @second
    lda RESULT
    jeq @idle
    stz RESULT
    cmp #$ff
    bne :+
    stz sent
    jmp @idle
:   word_a
    lda frame
    sec
    sbc last_time
    sta render_time
    byte_a
    lda page
    eor #$80
    sta pending
    ldx #0
    cmp #0
    beq :+
    ldx #$1600
:   stx $2116
    ldx #.loword(PICTURE)
    stx $4302
    lda sent
    cmp #2
    beq @fast
    inc dma_step
    ldx #$1600
    jsr upload
    bra @scroll
@fast:
    ldx #$1500
    jsr upload
    lda #50
    bra @show
@second:
    stz dma_step
    ldx #$2c00
    stx $2116
    ldx #.loword(PICTURE)+$1600
    stx $4302
    ldx #$1400
    jsr upload
    lda #100
@show:
    sta $211d
    stz $211d
    lda pending
    sta page
    sta $2120
    stz $2120
    lda sent
    sta shown_detail
    stz sent
    inc renders
    ldx CAMERA_ANGLE
    stx shown_angle
    ldx CAMERA_PITCH
    stx shown_pitch
    lda #$0f
    sta $2100
    bra @scroll
@idle:
    lda light_dirty
    beq :+
    jsr load_light
:   jsr animate_waves
    lda oam_ready
    beq @scroll
    jsr push_oam
    nop
@scroll:
    lda #$80
    sta $420c
    ldx sky_script
    stx $4372
    jsr scroll_view
@end:
    pld
    plb
    word_all
    ply
    plx
    pla
    plp
    rti
.a8
upload:
    stx $4305
    stz $4300
    lda #$19
    sta $4301
    lda #$41
    sta $4304
    lda #1
    sta $420b
    rts
