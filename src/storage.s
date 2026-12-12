; A locker stores counts by material. A record is reserved only for a
; nonempty locker, making empty boxes free to place and move.
.a16
.i16
ensure_devices:
    lda f:DEVICE_TAG
    cmp #$4b4c
    bne clear_devices
    lda f:FALL_TAG
    cmp #$5341
    bne clear_falling
    lda f:PULSE_TAG
    cmp #$504c
    beq devices_ready
    bra clear_pulses
clear_devices:
    lda #0
    ldx #$10fe
:   sta f:LOCKERS,x
    dex
    dex
    bpl :-
    lda #$4b4c
    sta f:DEVICE_TAG
clear_falling:
    lda #0
    ldx #126
:   sta f:FALLING,x
    dex
    dex
    bpl :-
    lda #$5341
    sta f:FALL_TAG
clear_pulses:
    lda #0
    sta f:PULSE_HEAD
    sta f:PULSE_END
    lda #$504c
    sta f:PULSE_TAG
devices_ready:
    rts

; Carry set if the targeted locker already has a nonempty record.
find_locker:
    ldx #$ffff
    stx locker_free
    ldx #0
@row:
    lda f:LOCKERS,x
    bne :+
    stx locker_free
    bra @next
:   cmp hit_addr
    beq @match
@next:
    txa
    clc
    adc #64
    tax
    cmp #4096
    bcc @row
    ldx locker_free
    stx locker_index
    clc
    rts
@match:
    stx locker_index
    sec
    rts

open_locker:
    jsr find_locker
    ldx locker_index
    bpl :+
    lda #49
    jmp notify
:   stz locker_single
    stz key_delay
    stz status
    lda #SC_LOCKER
    sta scene
    jmp draw_menu

; X = double the item ID. All counts are bytes in BW-RAM.
stored_count:
    txa
    lsr
    ora locker_index
    tax
    lda f:LOCKERS+2,x
    and #255
    rts

locker_info:
    ldx pack_sel
    lda pack_items,x
    and #255
    asl
    tax
    jsr stored_count
    ldy #9*64+28*2
    ldx #$1400
    stx menu_tmp3
    jsr quantity
    lda locker_single
    beq @end
    ldx #.loword(single_item)
    ldy #20*64+24*2
    lda #$1000
    jsr label
@end:
    rts
single_item: .asciiz "ONE"

locker_input:
    lda menu_keys
    bit #JOY_X
    beq :+
    lda locker_single
    eor #1
    sta locker_single
    rts
:   bit #JOY_A|JOY_Y
    jeq move_cursor
    ldx pack_sel
    lda pack_items,x
    and #255
    asl
    tax
    stx locker_item
    lda bag,x
    sta locker_carried
    jsr stored_count
    stx locker_slot
    sta locker_stock
    lda menu_keys
    bit #JOY_Y
    bne @take
    lda #99
    sec
    sbc locker_stock
    ldx creative
    bne @put
    cmp locker_carried
    bcc @put
    lda locker_carried
@put:
    jsr transfer_size
    clc
    adc locker_stock
    sta locker_stock
    lda creative
    bne @save
    lda locker_carried
    sec
    sbc locker_amount
    sta locker_carried
    bra @save
@take:
    lda #99
    sec
    sbc locker_carried
    ldx creative
    bne :+
    cmp locker_stock
    bcc :++
:   lda locker_stock
:   jsr transfer_size
    clc
    adc locker_carried
    sta locker_carried
    lda locker_stock
    sec
    sbc locker_amount
    sta locker_stock
@save:
    lda locker_amount
    bne :+
    lda #S_ERROR
    sta sfx
    rts
:   lda #S_PICKUP
    sta sfx
    lda creative
    bne :+
    ldx locker_item
    lda locker_carried
    sta bag,x
:   ldx locker_slot
    lda locker_stock
    byte_a
    sta f:LOCKERS+2,x
    word_a
    ; Release the record immediately if the last stack was taken.
    ldx locker_index
    ldy #24
@scan:
    lda f:LOCKERS+2,x
    bne @in_use
    inx
    inx
    dey
    bne @scan
    lda #0
    bra @mark
@in_use:
    lda hit_addr
@mark:
    ldx locker_index
    sta f:LOCKERS,x
    inc changed
    jmp save_game

transfer_size:
    cmp #0
    beq @end
    ldx locker_single
    beq @end
    lda #1
@end:
    sta locker_amount
    rts
