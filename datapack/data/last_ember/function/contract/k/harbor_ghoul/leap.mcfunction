# generated (tools/build/hunt_dp.py): off it goes
scoreboard players set #g_land le.hun 0
function last_ember:contract/k/harbor_ghoul/pos
execute as @a[tag=le.htg] at @s run function last_ember:contract/k/harbor_ghoul/land
execute if score #g_land le.hun matches 0 run return run function last_ember:contract/k/harbor_ghoul/no_leap
scoreboard players set #g_leap le.hun 120
scoreboard players set #g_miss le.hun 0
scoreboard players set #g_t le.hun 14
scoreboard players set #g_hh le.hun 240
scoreboard players set @s le.hus 3
tag @s add le.hodd
function last_ember:contract/k/harbor_ghoul/arc
playsound last_ember:creature.alghoul.attack hostile @a[distance=..64] ~ ~ ~ 2.4 0.8
playsound last_ember:creature.alghoul.attack_swoosh hostile @a[distance=..64] ~ ~ ~ 1.6 0.8
execute positioned ~ 63 ~ run function last_ember:contract/k/harbor_ghoul/splash
