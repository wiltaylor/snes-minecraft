; The voxel array lives in battery-backed memory. Two profile records
; accompany it. Invalidate the next record before filling it and write
; its signature last so an interrupted update leaves a usable profile.
.a16
.i16
PROFILE_TAG = $4c43
SAVE_VERSION = 1
PROFILE_SIZE = $1c0

.macro fields action
    action player_x,    8
    action player_y,   10
    action feet,       12
    action angle,      14
    action pitch,      16
    action WORLD_SEED, 18
    action clock_time, 20
    action day_count,  22
    action selected,   24
    action pick_level, 26
    action creative,   28
    action health,     30
    action armor,      32
    action boots,      34
    action home_x,     36
    action home_y,     38
    action home_z,     40
    action lit_count,  42
    action flight,     44
    action game_flags, 46
    action sound_mode, 48
    action diving,     50
    action breath,     52
    action last_pad,   54
.endmacro
.macro save_field variable, offset
    lda variable
    sta SAVE_BUF+offset
.endmacro
.macro load_field variable, offset
    lda SAVE_BUF+offset
    sta variable
.endmacro

profile_hash:
    lda #$7a31
    ldx #PROFILE_SIZE-2
:   asl
    adc #$3d09
    eor SAVE_BUF,x
    dex
    dex
    cpx #6
    bcs :-
    rts

; X selects one of two profiles. Carry set indicates a valid record.
read_record:
    lda f:PROFILE,x
    cmp #PROFILE_TAG
    bne @bad
    lda f:PROFILE+6,x
    cmp #SAVE_VERSION
    bne @bad
    ldy #0
:   lda f:PROFILE,x
    sta SAVE_BUF,y
    inx
    inx
    iny
    iny
    cpy #PROFILE_SIZE
    bcc :-
    jsr profile_hash
    cmp SAVE_BUF+2
    bne @bad
    sec
    rts
@bad:
    clc
    rts

probe_save:
    stz has_save
    stz save_offset
    stz save_seq
    ldx #0
    jsr read_record
    bcc @other
    inc has_save
    lda SAVE_BUF+4
    sta save_seq
@other:
    ldx #$0200
    jsr read_record
    bcc @end
    lda has_save
    beq @keep
    lda SAVE_BUF+4
    sec
    sbc save_seq
    bmi @end
@keep:
    lda #1
    sta has_save
    lda #$0200
    sta save_offset
    lda SAVE_BUF+4
    sta save_seq
@end:
    lda has_save
    beq @done
    ldx save_offset
    lda f:PROFILE+18,x
    sta title_seed
    lda f:PROFILE+48,x
    sta sound_mode
@done:
    rts

new_profile:
    jsr clear_devices
    lda #0
    sta f:PROFILE
    sta f:PROFILE+$0200
    stz save_offset
    stz save_seq
    rts

save_game:
    stz save_due
    inc save_seq
    lda save_seq
    sta SAVE_BUF+4
    lda #SAVE_VERSION
    sta SAVE_BUF+6
    fields save_field
    ldx #$7e
:   lda bag,x
    sta SAVE_BUF+$40,x
    dex
    dex
    bpl :-
    ldx #$fe
:   lda PLANTS,x
    sta SAVE_BUF+$c0,x
    dex
    dex
    bpl :-
    jsr profile_hash
    sta SAVE_BUF+2
    lda save_offset
    eor #$0200
    sta save_offset
    tax
    lda #0
    sta f:PROFILE,x
    ldy #2
:   lda SAVE_BUF,y
    sta f:PROFILE+2,x
    inx
    inx
    iny
    iny
    cpy #PROFILE_SIZE
    bcc :-
    ldx save_offset
    lda #PROFILE_TAG
    sta f:PROFILE,x
    rts

restore_game:
    jsr ensure_devices
    ldx save_offset
    jsr read_record
    fields load_field
    ldx #$7e
:   lda SAVE_BUF+$40,x
    sta bag,x
    dex
    dex
    bpl :-
    ldx #$fe
:   lda SAVE_BUF+$c0,x
    sta PLANTS,x
    dex
    dex
    bpl :-
    jsr stand_clear
    byte_a
    lda #3
    jsr request_land
    word_a
    inc light_dirty
    jsr update_clock
    rts

; A home spot can be built over after it is set. Find safe headroom
; above the same column rather than spawning inside a new wall.
stand_clear:
    lda player_x
    sta try_x
    lda player_y
    sta try_y
    lda feet
    sta try_z
:   jsr blocked
    bcc @free
    lda try_z
    and #$ff00
    clc
    adc #256
    sta try_z
    bra :-
@free:
    lda try_z
    sta feet
    clc
    adc #EYE
    sta player_z
    rts
