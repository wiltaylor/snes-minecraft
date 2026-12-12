; Loose sand responds to placement and removal of its support. Queue
; the column once even if several grains become unsupported together.
; The queue survives reset alongside the live terrain.
.a16
.i16
disturb_sand:
    lda f:WORLD,x
    and #255
    beq @scan
    cmp #IT_WATER
    beq @scan
    cmp #IT_SAND
    bne @done
@scan:
    phx
    txa
    and #$fff0
    inc a
    sta fall_column
    tax
@support:
    lda f:WORLD,x
    cmp #IT_SAND*256
    beq @start
    cmp #IT_SAND*256+IT_WATER
    beq @start
    inx
    txa
    and #15
    cmp #15
    bcc @support
    bra @restore
@start:
    ldx #$ffff
    stx fall_free
    ldx #126
@check:
    lda f:FALLING,x
    beq @available
    cmp fall_column
    beq @restore
    bra @next
@available:
    stx fall_free
@next:
    dex
    dex
    bpl @check
    ldx fall_free
    bmi @restore
    lda fall_column
    sta f:FALLING,x
@restore:
    plx
@done:
    rts

; Visit a staggered eighth of the queue each frame. A bottom-up sweep
; moves each grain at most one cell. Displaced water takes its place.
tick_sand:
    lda frame
    and #7
    asl
    tax
@slot:
    lda f:FALLING,x
    beq @next
    stx fall_slot
    tax
    stz fall_moved
    stz fall_blocked
@cell:
    lda f:WORLD,x
    cmp #IT_SAND*256
    beq @fall
    cmp #IT_SAND*256+IT_WATER
    bne @advance
@fall:
    jsr overlaps_player
    bcc @swap
    inc fall_blocked
    bra @advance
@swap:
    lda f:WORLD,x
    xba
    sta f:WORLD,x
    inc fall_moved
@advance:
    inx
    txa
    and #15
    cmp #15
    bcc @cell
    lda fall_moved
    beq @stable
    txa
    and #$fff0
    tax
    jsr cache_column
    inc changed
    inc save_due
    ldx fall_slot
    bra @next
@stable:
    ldx fall_slot
    lda fall_blocked
    bne @next
    sta f:FALLING,x
@next:
    txa
    clc
    adc #16
    tax
    cmp #128
    bcc @slot
    rts
