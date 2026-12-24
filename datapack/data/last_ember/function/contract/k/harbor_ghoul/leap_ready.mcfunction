# generated (tools/build/hunt_dp.py): it can: a second of warning first
scoreboard players set #g_land le.hun 0
execute as @a[tag=le.htg] at @s run function last_ember:contract/k/harbor_ghoul/land
execute if score #g_land le.hun matches 0 run return run function last_ember:contract/k/harbor_ghoul/miss
scoreboard players set @s le.hus 2
scoreboard players set @s le.hut 0
execute positioned ~ 63 ~ run playsound last_ember:creature.alghoul.agressive_snarl hostile @a[distance=..64] ~ ~ ~ 2.4 0.8
execute positioned ~ 63 ~ run function last_ember:contract/k/harbor_ghoul/splash
