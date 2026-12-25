# generated (tools/build/hunt_dp.py): off the boards into the nearest water of its own
scoreboard players set #g_st le.hun 0
function last_ember:contract/k/harbor_ghoul/pos
function last_ember:contract/k/harbor_ghoul/dive_to
attribute @s minecraft:movement_speed modifier remove last_ember:hunt_lit
attribute @s minecraft:movement_speed modifier remove last_ember:hunt_dry
scoreboard players operation #g_ex le.hun = #g_dx le.hun
scoreboard players operation #g_ez le.hun = #g_dz le.hun
scoreboard players set #g_ey le.hun 6030
scoreboard players set #g_hh le.hun 160
scoreboard players set @s le.hus 5
tag @s add le.hodd
function last_ember:contract/k/harbor_ghoul/arc
playsound last_ember:creature.alghoul.short_taunt hostile @a[distance=..64] ~ ~ ~ 2 0.9
