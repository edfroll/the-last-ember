# generated (tools/build/hunt_dp.py): at the point: a second of rumble on the spot
execute if score #c_has le.hun matches 0 run return 0
execute if score #c_first le.hun matches 1.. run return 0
execute if score #c_cool le.hun matches 1.. run return 0
scoreboard players set @s le.hus 3
scoreboard players set @s le.hut 0
execute positioned ~ 62 ~ run playsound last_ember:creature.scolopendromorph.movement_pre_emerge hostile @a[distance=..64] ~ ~ ~ 2.2 1
