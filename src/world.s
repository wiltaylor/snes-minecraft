; A cell in WORLD is a stack of sixteen material bytes. SURFACE caches
; the ground height << 10. When bit 15 is set, bits 0..3 and 4..8
; hold the start and exclusive end of the first suspended slab. Bit 9
; means that the general compositor must handle further disconnected runs
; or transparent glass. Glass is solid to the player, but cannot raise
; the occlusion edge or hide the cells behind it.
; Input X = column byte address, clobbers A,Y. 16-bit registers.
.a16
.macro read_stack dry
    lda f:WORLD,x
    and #255
    .if dry
        cmp #IT_WATER
        bne :+
        lda #0
:       cmp #0
    .endif
.endmacro

; The same run encoder produces a surface view and a diving view.
; Keeping both avoids rewriting the island when crossing the waterline.
.macro encode_stack dry
    .local bottom, air, gap, test, roof, solid, cap, more, post, pane, split
    ldy #0
bottom:
    read_stack dry
    beq air
    cmp #IT_GLASS
    beq pane
    inx
    iny
    cpy #16
    bcc bottom
    bra air
pane:
    tya
    xba
    asl
    asl
    sta $18
split:
    lda $18
    and #$7c00
    ora #$8200
    sta $18
    bra post
air:
    tya
    xba
    asl
    asl
    sta $18
    bra test
gap:
    read_stack dry
    bne roof
    inx
    iny
test:
    cpy #16
    bcc gap
    bra post
roof:
    cmp #IT_GLASS
    beq split
    tya
    ora #$8000
    ora $18
    sta $18
solid:
    inx
    iny
    cpy #16
    bcs cap
    read_stack dry
    beq cap
    cmp #IT_GLASS
    beq split
    bra solid
cap:
    tya
    asl
    asl
    asl
    asl
    ora $18
    sta $18
more:
    iny
    inx
    cpy #16
    bcs post
    read_stack dry
    beq more
    lda #$0200
    tsb $18
post:
    lda $16
    lsr
    lsr
    lsr
    tax
    lda $18
.endmacro

cache_far:
    jsr cache_column
    rtl
cache_column:
    stx $16
    encode_stack 0
    sta f:SURFACE,x
    ldx $16
    encode_stack 1
    sta f:SEAFLOOR,x
    ldx $16
    rts

.a8
load_land:
    lda #2
request_land:
    sta REQUEST
@wait:
    wai
    jsr audio_step
    word_a
    lda LAND_PROGRESS
    asl
    cmp title_progress
    beq @status
    stz title_dirty
    ldx title_progress
@bar:
    lda #$2400+'='-32
    sta MENU_MAP+21*64+8*2,x
    inx
    inx
    txa
    lsr
    cmp LAND_PROGRESS
    bcc @bar
    stx title_progress
    inc title_dirty
@status:
    byte_a
    lda RESULT
    beq @wait
    stz RESULT
    rts

; The optional cabin is applied exactly once to a new Free Build world.
; Ordinary edits keep the height and lamp maps consistent.
.a16
install_cabin:
    ldy #0
@block:
    tyx
    lda f:$c26800,x
    cmp #$ffff
    beq @done
    pha
    lda f:$c26802,x
    and #255
    plx
    phy
    jsr edit
    ply
    iny
    iny
    iny
    bra @block
@done:
    lda #$2680
    sta player_x
    sta home_x
    lda #$1f80
    sta player_y
    sta home_y
    lda #35
    sta angle
    lda #10
    sta pitch
    lda #$a600
    sta clock_time
    jmp update_clock
