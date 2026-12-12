.setcpu "65816"
.smart
.macpack longbranch
.include "items.inc"
.include "recipes.inc"
.include "common.inc"

.segment "HEADER"
.byte "00CLTE",0,0,0,0,0,0,0,0,0,0
.byte "CAIRNLIGHT           "
.byte $23, $35, 12, 7, 1, $33, 0
.word $FFFF, 0
.word 0,0,trap,trap,trap,vblank,0,trap
.word 0,0,trap,0,trap,trap,reset,trap

.segment "CODE"
.include "console.s"
.include "game.s"
.include "world.s"
.include "light.s"
.include "interact.s"
.include "survival.s"
.include "tide.s"
.include "sand.s"
.include "garden.s"
.include "hud.s"
.include "time.s"
.include "menu.s"
.include "craft.s"
.include "storage.s"
.include "devices.s"
.include "signal.s"
.include "chart.s"
.include "save.s"
.include "title.s"
.include "pause.s"
.include "audio.s"
.include "wildlife.s"
item_tables
recipe_tables

.segment "SA"
.include "render.s"
.include "generator.s"
