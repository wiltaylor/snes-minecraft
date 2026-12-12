; A and X/Y sizes at the entry of each routine are part of its interface.
.macro byte_a
    sep #$20
.endmacro
.macro word_a
    rep #$20
.endmacro
.macro word_all
    rep #$30
.endmacro

; Shared cartridge RAM. The SNES and the SA-1 see the same physical pages.
WORLD        = $400000             ; 64 x 64 x 16, contiguous columns
SURFACE      = $410000             ; height cache, two bytes per column
PICTURE      = $412000             ; 168 8bpp tiles
SEAFLOOR     = $416000             ; column runs with tide cells omitted
LIGHTS       = $418000             ; four 4 KiB levels of local illumination
; Mailbox in SA-1 I-RAM. Use the $3000 mirror on either processor.
REQUEST      = $3100
RESULT       = $3101
CAMERA_X     = $3102
CAMERA_Y     = $3104
CAMERA_Z     = $3106
CAMERA_ANGLE = $3108
CAMERA_PITCH = $310a
BUFFER_ID    = $310c

JOY_B      = $8000
JOY_Y      = $4000
JOY_SELECT = $2000
JOY_START  = $1000
JOY_UP     = $0800
JOY_DOWN   = $0400
JOY_LEFT   = $0200
JOY_RIGHT  = $0100
JOY_A      = $0080
JOY_X      = $0040
JOY_L      = $0020
JOY_R      = $0010
player_x = $20
player_y = $22
player_z = $24
angle    = $26
pitch    = $28
QUALITY      = $310d          ; 1 = 112 rays, 2 = 56 rays
CANCEL       = $310e
shown_angle  = $2a
shown_pitch  = $2c
shown_detail = $2e
moved        = $30
changed      = $32
velocity     = $34
feet         = $36
grounded     = $38
swimming     = $3a
move_x       = $3c
move_y       = $3e
try_x        = $40
try_y        = $42
try_z        = $44
test_z       = $46
test_count   = $48
test_x       = $4a
test_y       = $4c
test_cell    = $4e
clip_min_x   = $50
clip_min_y   = $52
clip_max_x   = $54
clip_max_y   = $56
climb        = $58

; Player aim, interactions and inventory.
aim_dx       = $5a
aim_dy       = $5c
aim_dz       = $5e
aim_tx       = $60
aim_ty       = $62
aim_tz       = $64
aim_ix       = $66
aim_iy       = $68
aim_iz       = $6a
aim_cx       = $6c
aim_cy       = $6e
aim_cz       = $70
aim_limit    = $72
hit_addr     = $74
hit_item     = $76
hit_range    = $78
build_addr   = $7a
mine_addr    = $7c
mine_time    = $7e
mine_total   = $80
swing        = $82
cooldown     = $84
selected     = $86
pick_level   = $88
creative     = $8a
health       = $8c
message      = $8e
message_time = $90
give_item    = $92
give_count   = $94
bag          = $0200              ; one word per item ID
belt         = $0260              ; six quick slots (words)
FOCUS = $3110
OAM         = $0400
oam_ready   = $96
hud_idx     = $98
hud_x       = $9a
hud_y       = $9c
hud_value   = $9e
sun_phase   = $a0
hud_label   = $a2
WORLD_SEED = $3112
clock_time   = $a4
light_dirty  = $a6
sky_script   = $a8

; Menu state. NMI consumes a complete nametable only after menu_ready.
scene       = $aa
in_menu     = $ac
menu_ready  = $d6
pack_sel    = $ae
craft_sel   = $b0
note_sel    = $b2
pause_sel   = $b4
key_delay   = $b6
menu_keys   = $b8
menu_index  = $ba
menu_tmp    = $bc
menu_tmp2   = $be
menu_tmp3   = $c0
recipe_idx  = $c2
status      = $c4
stations    = $c6
found       = $c8
armor       = $ca
boots       = $cc
home_x      = $ce
home_y      = $d0
home_z      = $d2
lit_count   = $d4
MENU_MAP    = $0800
SC_PLAY     = 0
SC_PACK     = 1
SC_CRAFT    = 2
SC_CHART    = 3
SC_NOTES    = 4
SC_PAUSE    = 5
SC_TITLE    = 6

; Survival state
flight       = $d8
b_window     = $da
air_jump     = $dc
descent      = $de
hurt_time    = $e0
jump_buffer  = $e2
on_ground    = $e4
at_feet      = $e6
impact_vy   = $e8
day_count    = $ea
plant_index  = $ec
plant_cell   = $ee
plant_kind   = $f0
collection   = $f2
pickup_time  = $f4
mob_target   = $f6
pickup_count = $f8
game_flags   = $fa

PLANTS      = $1200               ; 64 four-byte growth records
PLANT_SCAN  = $1300
PLANT_TEST  = $1302
SHADOW      = $3114
HAND_LIGHT  = $3116
WATER_VIEW  = $3118
LAND_PROGRESS = $311a

; Cartridge and title screen
PROFILE     = $41e000
SAVE_BUF    = $1400
save_seq    = $0100
save_offset = $0102
save_hash   = $0104
has_save    = $0106
save_due    = $0108
title_row   = $010a
title_seed  = $010c
confirm     = $010e
title_fade  = $0110
title_dirty = $0112
title_tick  = $0114
sound_mode  = $0116
SC_WIN      = 7
audio_active   = $0118
audio_token    = $011a
music_base     = $011c
music_pos      = $011e
beat_delay     = $0120
sfx            = $0122
last_sound     = $0124
pending_unmute = $0126

; Three local creatures, each with a 32-byte state record.
cr_x           = $1000
cr_y           = $1002
cr_z           = $1004
cr_hp          = $1006
cr_wait        = $1008
cr_visible     = $100a
cr_left        = $100c
cr_top         = $100e
cr_size        = $1010
cr_scare       = $1012
cr_origin_z    = $1014
cr_blink       = $1016
cr_index       = $0160
cr_night       = $0162
cr_ambient     = $0164
cr_dist        = $0166
cr_dx          = $0168
cr_dy          = $016a
cr_dz          = $016c
cr_sin         = $016e
cr_cos         = $0170
cr_scratch     = $0172
cr_sign        = $0174
cr_near        = $0176
cr_sprite      = $0178
cr_frame       = $017a
cr_id          = $017c
cr_range       = $017e
cr_ticks       = $0180
cr_visible_n   = $0182

; The storage records and travel list live beyond both player profiles.
SC_LOCKER       = 8
LOCKERS         = $41e400           ; 64 records of 64 bytes
WAY_POINTS      = $41f400           ; 128 two-byte addresses
DEVICE_TAG      = $41f500
locker_index    = $0184
locker_free     = $0186
locker_single   = $0188
locker_slot     = $018a
locker_item     = $018c
locker_stock    = $018e
locker_carried  = $0190
locker_amount   = $0192
gate_base       = $0194
way_target      = $0196
way_index       = $0198
dust_time       = $019a
running         = $019c
build_timer     = $019e
dust_sprite     = $01a0
standing_way    = $01a2
hide_hud        = $01a4
cabin_start     = $01a6
diving          = $01a8
breath          = $01aa
submerged       = $01ac
sampling        = $01ae
inspect_addr    = $01b0
inspect_time    = $01b2
wave_phase      = $01b4
fall_slot       = $01b6
fall_free       = $01b8
fall_column     = $01ba
fall_moved      = $01bc
fall_blocked    = $01be
title_progress  = $01c0
standing_pad    = $01c2
last_pad        = $01c4
pulse_origin    = $01c6
pulse_candidate = $01c8
FALL_TAG        = $41f502
FALLING         = $41f510          ; 64 active sand columns in battery RAM
PULSE_TAG       = $41f600
PULSE_HEAD      = $41f602
PULSE_END       = $41f604
PULSE_QUEUE     = $41f610          ; 128 tiles and endpoints, including visited nodes
BREATH_MAX      = 900
