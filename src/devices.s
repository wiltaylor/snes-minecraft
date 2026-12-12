; The gate occupies one column. Its moving parts are written together
; before edit publishes the new surface height to the renderer.
.a16
.i16
place_gate:
    stx gate_base
    txa
    and #15
    cmp #14
    bcs @short
    lda f:WORLD+1,x
    bne @short
    inx
    jsr overlaps_player
    bcs @short
    inx
    jsr overlaps_player
    bcs @short
    jsr shut_gate
    clc
    rts
@short:
    lda #46
    jsr notify
    sec
    rts

gate_address:
    ldx hit_addr
    lda hit_item
    cmp #IT_GATE
    beq @base
    dex
    cmp #IT_PANEL
    beq @base
    dex
@base:
    stx gate_base
    rts

toggle_gate:
    jsr gate_address
    lda hit_item
    cmp #IT_OPEN
    beq @close
    lda #0
    sta f:WORLD,x
    inx
    inx
    lda #IT_OPEN
    jsr edit
    bra @moved
@close:
    lda f:WORLD,x
    bne @blocked
    jsr overlaps_player
    bcs @blocked
    inx
    jsr overlaps_player
    bcs @blocked
    jsr shut_gate
@moved:
    lda #S_WOOD
    sta sfx
    lda #12
    sta swing
    jmp aim
@blocked:
    lda #45
    jmp notify

shut_gate:
    ldx gate_base
    lda #IT_GATE+IT_PANEL*256
    sta f:WORLD,x
    inx
    inx
    lda #IT_CASE
    jmp edit

; A waystone joins an ordered loop. Breaking a stone frees its slot.
register_way:
    ldx #0
@slot:
    lda f:WAY_POINTS,x
    beq @free
    inx
    inx
    cpx #256
    bcc @slot
    lda #60
    jsr notify
    sec
    rts
@free:
    lda build_addr
    sta f:WAY_POINTS,x
    clc
    rts

find_way:
    ldx #0
@next:
    lda f:WAY_POINTS,x
    cmp hit_addr
    beq @found
    inx
    inx
    cpx #256
    bcc @next
    clc
    rts
@found:
    sec
    rts

travel:
    jsr find_way
    bcc @single
    stx way_index
@next:
    txa
    clc
    adc #2
    and #255
    tax
    cpx way_index
    beq @single
    lda f:WAY_POINTS,x
    beq @next
    sta way_target
    and #$03f0
    asl
    asl
    asl
    asl
    ora #$80
    sta try_x
    lda way_target
    and #$fc00
    lsr
    lsr
    ora #$80
    sta try_y
    lda way_target
    and #15
    inc a
    xba
    sta try_z
    jsr blocked
    bcs @blocked
    lda try_x
    sta player_x
    lda try_y
    sta player_y
    lda try_z
    sta feet
    clc
    adc #EYE
    sta player_z
    stz velocity
    stz impact_vy
    stz diving
    jsr fresh_air
    stz mob_target
    inc changed
    inc save_due
    lda #S_BEACON
    sta sfx
    jsr underfoot
    jsr init_flock
    jsr aim
    lda #55
    jmp notify
@single:
    lda #51
    jmp notify
@blocked:
    lda #52
    jmp notify

; Carry set cancels the mining operation, leaving the terrain intact.
release_device:
    lda hit_item
    cmp #IT_WAY
    bne @locker
    jsr find_way
    bcc @ok
    lda #0
    sta f:WAY_POINTS,x
    bra @ok
@locker:
    cmp #IT_LOCKER
    bne @gate
    jsr find_locker
    bcc @ok
    lda #48
    jsr notify
    sec
    rts
@gate:
    cmp #IT_GATE
    beq @panels
    cmp #IT_PANEL
    beq @panels
    cmp #IT_CASE
    bne @ok
@panels:
    jsr gate_address
    lda #0
    sta f:WORLD,x
    byte_a
    sta f:WORLD+2,x
    word_a
@ok:
    clc
    rts

turn_dial:
    lda clock_time
    cmp #$3800
    bcc @morning
    cmp #$6000
    bcc @noon
    cmp #$a800
    bcc @sunset
    cmp #$d000
    bcc @midnight
@morning:
    inc day_count
    lda #$4000
    ldx #56
    bra @set
@noon:
    lda #$7800
    ldx #57
    bra @set
@sunset:
    lda #$b800
    ldx #58
    bra @set
@midnight:
    lda #$0800
    ldx #59
@set:
    sta clock_time
    lda #S_BEACON
    sta sfx
    inc save_due
    txa
    jmp notify
