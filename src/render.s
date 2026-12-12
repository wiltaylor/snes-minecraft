.a8
.i8
sa_start:
    sei
    clc
    xce
    cld
    word_all
    ldx #$07ff
    txs
    lda #0
    tcd
    byte_a
    lda #$ff
    sta $222a
    lda #$80
    sta $2227
    stz $2225
    stz $2250
@wait:
    lda REQUEST
    beq @wait
    stz REQUEST
    cmp #1
    beq @view
    cmp #2
    bne @cache
    jsr new_land
@cache:
    word_a
    jsl rebuild_lights
    ; A restored world only needs the cache pass. On new islands
    ; generation has already filled the first half of the title bar.
    lda #$0fff
    ldx LAND_PROGRESS
    beq :+
    lda #$1fff
:   sta $1a
    ldx #0
:   jsl cache_far
    txa
    clc
    adc #16
    tax
    and $1a
    bne :-
    inc LAND_PROGRESS
    cpx #0
    bne :-
    byte_a
    lda #1
    bra @signal
@view:
    jsr draw_world
    lda CANCEL
    beq :+
    lda #$ff
    bra @signal
:   lda #1
@signal:
    sta RESULT
    bra @wait

; SA-1 direct page in fast internal RAM. All world positions are 8.8.
; Ray direction is camera forward + screen x * camera right / focal.
sx        = $00
ray_x     = $02
ray_y     = $04
tx        = $06
ty        = $08
dx        = $0a
dy        = $0c
step_x    = $0e
step_y    = $10
origin    = $12
cell      = $14
near      = $16
far       = $18
normal    = $1a
limit     = $1c
height    = $1e
origin_z  = $20
horizon   = $22
proj_base = $24
proj      = $26     ; 24-bit indirect pointer
upper     = $2a
lower     = $2c
z0        = $2e
z1        = $30
tile      = $32
plane     = $34     ; 24-bit indirect pointer
tex       = $38     ; 24-bit indirect pointer
dest      = $3c
stop      = $3e
partial_u = $40
side_u    = $42
side_v    = $44
v_step    = $46
u_base    = $48
v_base    = $4a
dda_index = $4c
extra_n   = $4e
face      = $50
ceiling   = $52
gap       = $54
base_idx  = $56
border    = $58
scan      = $5a
eye_columns = $5c
sky_ptr = $5e
sky_top = $62
saved_edge = $64
slab      = $66
ray_stride = $68
ray_end   = $6a
previous_top = $6c
prior_slab   = $6e
pane_run     = $70
strip     = $0200
extras    = $0300
FAR_CLIP  = 13*256
TEXTURES  = $c6
PROJECT   = $c8
PLANES    = $d0

; 16 levels * 16 sublevels, indexed through 8 ROM banks.
draw_world:
    word_a
    lda CAMERA_Z
    lsr
    lsr
    lsr
    lsr
    sta origin_z
    and #$0f
    lsr
    ldx CAMERA_Z
    cpx #$1100
    bcc :+
    clc
    adc #$f0-PROJECT
:   clc
    adc #PROJECT
    sta proj+2
    stz proj
    lda CAMERA_Z
    and #$fff0
    asl
    asl
    sta eye_columns
    lda CAMERA_Z
    and #$ff00
    asl
    asl
    eor #$ffff
    sec
    adc #$4000
    cpx #$1100
    bcc :+
    clc
    adc #6*1024
:   sta proj_base
    lda CAMERA_Z
    bit #$10
    beq :+
    lda proj_base
    ora #$8000
    sta proj_base
:   lda CAMERA_PITCH
    clc
    adc #48
    sta horizon
    lda #128
    sec
    sbc horizon
    bpl :+
    lda #0
:   cmp #161
    bcc :+
    lda #160
:   sta sky_top
    lda CAMERA_Y
    and #$3f00
    lsr
    sta origin
    lda CAMERA_X
    xba
    and #63
    asl
    ora origin
    sta origin
    lda #TEXTURES
    sta tex+2
    lda CAMERA_ANGLE
    xba
    clc
    adc #16
    sta dda_index
    ldx #2
    ldy #224
    lda QUALITY
    and #255
    cmp #1
    beq :+
    ldx #4
    ldy #112
:   stx ray_stride
    sty ray_end
    stz sx
@column:
    jsr ray_init
    jsr cast
    jsr compose
    jsr store_strip
    lda dda_index
    clc
    adc ray_stride
    sta dda_index
    lda CANCEL
    and #255
    bne @finish
    inc sx
    inc sx
    lda sx
    cmp ray_end
    bcc @column
@finish:
    byte_a
    rts

; Distance to the first boundary = distance per cell * fractional gap.
; Use signed multiplication only for positive quantities here.
.macro ray_axis pos, table, vector, delta, step, nxt, stride
    .local neg, skip, regular
    ldx dda_index
    lda f:table,x
    sta vector
    bne regular
    lda #$7fff
    sta nxt
    bra skip
regular:
    bpl :+
    eor #$ffff
    inc a
:   asl
    tax
    lda f:$c50400,x
    sta delta
    sta $2251
    lda pos
    and #$00ff
    ldx #(-stride & $ffff)
    bit vector
    bmi neg
    eor #$00ff
    inc a
    ldx #stride
neg:
    sta $2253
    stx step
    lda $2307
    sta nxt
skip:
.endmacro

.a16
ray_init:
    ray_axis CAMERA_X, $c30000, ray_x, dx, step_x, tx, 2
    ray_axis CAMERA_Y, $c40000, ray_y, dy, step_y, ty, 128
    lda step_x
    and #$0080
    beq :+
    lda #$007e
:   sta border
    stz near
    stz normal
    stz extra_n
    stz prior_slab
    lda eye_columns
    sta height
    lda origin
    sta cell
    lda #96
    sta limit
    rts

; Walk a horizontal grid line front to back. Each visited cell can
; cover a range of screen rows. The occlusion edge only moves upward.
.macro load_column
    lda WATER_VIEW
    beq :+
    lda f:SEAFLOOR,x
    bra :++
:   lda f:SURFACE,x
:
.endmacro

cast:
@cell:
    lda tx
    cmp ty
    bcc :+
    lda ty
:   sta far
    ldx cell
    load_column
    bpl @plain
    jsr suspended
    bra @surface
@plain:
    stz prior_slab
@surface:
    beq @advance
    ldx height
    stx previous_top
    sta height
    clc
    adc proj_base
    sta base_idx
    lda height
    cmp eye_columns
    bcs @check_near
    lda far
    cmp #FAR_CLIP
    bcc @project
    lda #FAR_CLIP
    bra @project
@check_near:
    lda near
@project:
    lsr
    lsr
    and #$03fe
    clc
    adc base_idx
    tay
    lda [proj],y
    clc
    adc horizon
    sta upper
    bmi @visible
    cmp limit
    bcs @advance
@visible:
    jsr ground
    lda limit
    beq @done
@advance:
    lda far
    cmp #FAR_CLIP
    bcs @done
    sta near
    cmp tx
    bne @y
    clc
    adc dx
    sta tx
    lda #$4000
    sta normal
    lda cell
    clc
    adc step_x
    sta cell
    and #$007e
    cmp border
    jne @cell
    rts
@y: clc
    adc dy
    sta ty
    lda #$8000
    sta normal
    lda cell
    clc
    adc step_y
    sta cell
    cmp #$2000
    jcc @cell
@done:
    rts

; Save non-contiguous stacks for compositing after the terrain. A
; previous floor is still a hard clip for a later tree or cave roof.
suspended:
    sta slab
    bit #$0200
    bne queue_extra
    ; The previous stack covers everything up to its own height at
    ; this boundary. If the next slab starts there or lower, its gap
    ; cannot be seen and its top becomes the effective ground.
    and #$000f
    xba
    asl
    asl
    cmp height
    beq @continuous
    bcs queue_extra
@continuous:
    stz prior_slab
    lda slab
    and #$01f0
    asl
    asl
    asl
    asl
    asl
    asl
    rts
queue_extra:
    ldx extra_n
    lda cell
    sta extras,x
    lda near
    sta extras+2,x
    lda far
    cmp #FAR_CLIP
    bcc :+
    lda #FAR_CLIP
:   sta extras+4,x
    lda limit
    sta extras+6,x
    ; Where two adjacent slabs touch, only the exposed horizontal
    ; plane needs drawing. A zero normal suppresses the hidden wall.
    lda normal
    beq @record
    lda slab
    bit #$0200
    bne @edge
    ldy prior_slab
    beq @edge
    and #$000f
    sta scan
    tya
    and #$000f
    cmp scan
    beq @upper
    bcs @edge
@upper:
    lda slab
    and #$01f0
    sta scan
    tya
    and #$01f0
    cmp scan
    bcc @edge
    lda #0
    bra @record
@edge:
    lda normal
@record:
    sta extras+8,x
    lda slab
    sta prior_slab
    sta extras+10,x
    txa
    clc
    adc #12
    sta extra_n
    lda slab
    and #$7c00
    rts

; Draw the exposed side down to the previous clip and the top up to
; the far edge of this cell. Height is a projection-table byte offset.
ground:
    lda cell
    asl
    asl
    asl
    sta tile
    ; A level or descending step cannot expose a front face.
    lda height
    cmp previous_top
    bcc @flat
    beq @flat
    lsr
    lsr
    xba
    sta z1
    stz z0
    jsr project_near
    sta lower
    cmp limit
    bcs @floor
    jsr wall
    lda lower
    sta limit
    bra @floor
@flat:
    lsr
    lsr
    xba
    sta z1
@floor:
    lda upper
    bpl :+
    lda #0
:   cmp limit
    bcs @end
    sta dest
    lda limit
    sta stop
    lda dest
    sta limit
    lda z1
    dec a
    clc
    adc tile
    tax
    lda z1
    asl
    asl
    asl
    asl
    sta face
    jsr top_plane
@end:
    rts

project_near:
    lda near
    lsr
    lsr
    and #$03fe
    clc
    adc base_idx
    tay
    lda [proj],y
    clc
    adc horizon
    bpl :+
    lda #0
:   rts

; Sample a horizontal plane. The division F*height/row is tabled.
; For each pixel the SA-1 gives both world-space texture coordinates.
top_plane:
    jsr light_texture
    lda f:WORLD,x
    and #$00ff
    xba
    sta tex
    lda origin_z
    sec
    sbc face
    bpl :+
    eor #$ffff
    inc a
    pha
    lda tex
    ora #$c000
    sta tex
    pla
:   ldx #PLANES
    cmp #128
    bcc :+
    inx
    cmp #256
    bcc :+
    ldx #$ee
:   stx plane+2
    and #127
    xba
    asl
    sta plane
    ldx dest
@pixel:
    txa
    sec
    sbc horizon
    bpl :+
    eor #$ffff
:   asl
    tay
    lda [plane],y
    sta $2251
    lda ray_x
    sta $2253
    clc
    lda $2307
    adc CAMERA_X
    and #$00f0
    sta partial_u
    lda ray_y
    sta $2253
    clc
    lda $2307
    adc CAMERA_Y
    and #$00f0
    lsr
    lsr
    lsr
    lsr
    ora partial_u
    tay
    byte_a
    lda [tex],y
    beq @through
    sta a:strip,x
    inx
    cpx stop
    bcs @done
    ldy ray_stride
    cpy #4
    bne @fine
    sta a:strip,x
    inx
    cpx stop
    bcs @done
@fine:
    word_a
    bra @pixel
@through:
    inx
    cpx stop
    bcs @done
    ldy ray_stride
    cpy #4
    bne @fine
    inx
    cpx stop
    bcc @fine
@done:
    word_a
    rts

; Choose a pre-shaded 64 KiB bank. Keep the focused voxel readable
; where the surface would otherwise disappear into its neighbours.
light_texture:
    lda SHADOW
    bne @local
@day:
    cpx FOCUS
    beq @focus
    lda near
    cmp #10*256
    bcs @far
    cmp #6*256
    bcs @mist
    lda #TEXTURES
@write:
    sta tex+2
    rts
@focus:
    lda #$d5
    bra @write
@mist:
    lda #$d2
    bra @write
@far:
    lda #$d3
    bra @write
@local:
    lda HAND_LIGHT
    beq @map
    lda near
    cmp #2*256
    bcc @bright
    cmp #4*256
    bcc @warm
@map:
    phx
    txa
    and #15
    asl
    tax
    lda f:floor_bands,x
    ora cell
    lsr
    tax
    lda f:LIGHTS,x
    and #255
    plx
    cmp #2
    bcs @bright
    cmp #1
    beq @warm
    lda SHADOW
    cmp #2
    beq @day
    cpx FOCUS
    beq @focus
    lda #$d4
    bra @write
@warm:
    lda #$e9
    bra @lit
@bright:
    lda #$ea
@lit:
    cpx FOCUS
    bne @write
    lda #$eb
    bra @write
floor_bands:
    .repeat 16,i
        .word (i/4)*$2000
    .endrepeat

; A vertical face can expose several material layers. Screen y at
; each horizontal seam is projected with the same routine as the floor.
wall:
    lda near
    sta $2251
    lda normal
    cmp #$8000
    beq :+
    lda ray_y
    sta $2253
    lda CAMERA_Y
    bra :++
:   lda ray_x
    sta $2253
    lda CAMERA_X
:   clc
    adc $2307
    and #$00f0
    ora normal
    sta side_u
    lda near
    lsr
    lsr
    and #$03fe
    tax
    lda f:$c51000,x
    sta v_step
    sta $2251
    lda lower
    sec
    sbc horizon
    sta $2253
    lda v_step
    lsr
    clc
    adc $2306
    sta side_v
    lda origin_z
    and #$000f
    xba
    eor #$ffff
    sec
    adc side_v
    sta side_v
    lda lower
    sta dest
    lda z1
    sta scan
@block:
    dec scan
    lda scan
    clc
    adc tile
    tax
    jsr light_texture
    lda f:WORLD,x
    and #$00ff
    xba
    ora side_u
    sta tex
    lda base_idx
    sec
    sbc #1024
    sta base_idx
    jsr project_near
    cmp limit
    bcc :+
    lda limit
:   sta stop
    ldx dest
    cpx stop
    bcs @next
@loop:
    lda side_v+1
    and #$000f
    tay
    byte_a
    lda [tex],y
    beq :+
    sta a:strip,x
:   word_a
    lda side_v
    clc
    adc v_step
    sta side_v
    inx
    cpx stop
    bcc @loop
@next:
    stx dest
    cpx limit
    bcs @done
    lda scan
    cmp z0
    bne @block
@done:
    rts

compose:
    lda limit
    beq @extra
    lda dda_index
    and #$00ff
    sec
    sbc #16
    tax
    lda CAMERA_ANGLE
    asl
    clc
    adc f:$c51800,x
    and #$01ff
    xba
    sta sky_ptr
    and #1
    clc
    adc #$da
    ldx WATER_VIEW
    beq :+
    clc
    adc #$f8-$da
:   sta sky_ptr+2
    lda sky_ptr
    and #$ff00
    ora sky_top
    sta sky_ptr
    ldx limit
    lda a:strip,x
    sta saved_edge
    ldy #0
@sky:
    lda [sky_ptr],y
    sta a:strip,y
    iny
    iny
    cpy limit
    bcc @sky
    ; Odd runs must not overwrite the first terrain pixel.
    beq @extra
    dey
    lda saved_edge
    byte_a
    sta a:strip,y
    word_a
@extra:
    lda extra_n
    beq @done
    sec
    sbc #12
    sta extra_n
    tax
    lda extras,x
    sta cell
    asl
    asl
    asl
    sta tile
    lda extras+2,x
    sta near
    lda extras+4,x
    sta far
    lda extras+6,x
    sta limit
    lda extras+8,x
    sta normal
    lda extras+10,x
    bit #$0200
    bne :+
    and #$000f
    sta z0
    lda extras+10,x
    and #$01f0
    lsr
    lsr
    lsr
    lsr
    sta z1
    jsr draw_run
    bra @extra
:   jsr draw_extra
    bra @extra
@done:
    rts

; Locate each separate run above the ground. A pane can be directly
; on the ground, or between opaque runs. Draw its frame and reflections
; over the distant cells, leaving the other texels untouched.
.macro read_island
    lda f:WORLD,x
    and #255
    cmp #IT_WATER
    bne :+
    ldy WATER_VIEW
    beq :+
    lda #0
:   cmp #0
.endmacro
draw_extra:
    ldx cell
    load_column
    and #$7c00
    lsr
    lsr
    xba
    sta gap
@air:
    lda gap
    cmp #16
    bcs @done
    clc
    adc tile
    tax
    read_island
    bne @solid
    inc gap
    bra @air
@solid:
    stz pane_run
    cmp #IT_GLASS
    bne :+
    inc pane_run
:   lda gap
    sta z0
@extend:
    inc gap
    lda gap
    cmp #16
    bcs @run
    inx
    read_island
    beq @run
    cmp #IT_GLASS
    bne @opaque
    lda pane_run
    bne @extend
    bra @run
@opaque:
    lda pane_run
    beq @extend
@run:
    lda gap
    sta z1
    jsr draw_run
    bra @air
@done:
    rts

draw_run:
    lda z1
    xba
    asl
    asl
    clc
    adc proj_base
    sta base_idx
    jsr project_near
    sta lower
    cmp limit
    bcs :+
    ldx normal
    beq :+
    jsr wall
:   lda z1
    xba
    lsr
    lsr
    lsr
    lsr
    cmp origin_z
    bcc @top
    lda z0
    xba
    lsr
    lsr
    lsr
    lsr
    cmp origin_z
    bcc @end
    beq @end
    sta face
    lda z0
    xba
    asl
    asl
    clc
    adc proj_base
    sta base_idx
    jsr project_near
    sta dest
    jsr project_far
    cmp limit
    bcc :+
    lda limit
:   sta stop
    cmp dest
    bcc @end
    beq @end
    lda z0
    clc
    adc tile
    tax
    jmp top_plane
@top:
    sta face
    lda lower
    cmp limit
    bcc :+
    lda limit
:   sta stop
    lda z1
    xba
    asl
    asl
    clc
    adc proj_base
    sta base_idx
    jsr project_far
    cmp stop
    bcs @end
    sta dest
    lda z1
    dec a
    clc
    adc tile
    tax
    jmp top_plane
@end:
    rts

project_far:
    lda far
    lsr
    lsr
    and #$03fe
    clc
    adc base_idx
    tay
    lda [proj],y
    clc
    adc horizon
    bpl :+
    lda #0
:   rts

; Mode 7 swaps x and y on display, allowing vertical spans to be
; copied as words instead of scattering a byte per scanline.
store_strip:
    ldx sx
    lda f:$c50800,x
    tax
    .repeat 48, i
        lda a:strip + i*2
        sta f:PICTURE + (i/4)*64 + (i .mod 4)*2,x
    .endrepeat
    rts
