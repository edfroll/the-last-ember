# generated (tools/build/hunt_dp.py): under water
data merge entity @s {NoAI:1b,Motion:[0.0d,0.0d,0.0d]}
attribute @s minecraft:movement_speed modifier remove last_ember:hunt_lit
attribute @s minecraft:movement_speed modifier remove last_ember:hunt_dry
scoreboard players set #g_loss le.hun 0
scoreboard players set @s le.hus 6
scoreboard players set @s le.hut 0
function last_ember:contract/k/harbor_ghoul/pos
execute positioned ~ 63 ~ run playsound minecraft:entity.generic.splash hostile @a[distance=..32] ~ ~ ~ 1 0.5
