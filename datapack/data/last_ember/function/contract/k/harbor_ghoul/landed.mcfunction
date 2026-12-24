# generated (tools/build/hunt_dp.py): the end of the arc: on the boards, or under water
tag @s remove le.hodd
execute if score #g_now le.hun matches 5 positioned ~ 63 ~ run function last_ember:contract/k/harbor_ghoul/splash
execute if score #g_now le.hun matches 5 run return run function last_ember:contract/k/harbor_ghoul/travel
scoreboard players set @s le.hus 4
scoreboard players set @s le.hut 0
scoreboard players set #g_far le.hun 0
scoreboard players set #g_farh le.hun 0
data merge entity @s {NoAI:0b,Motion:[0.0d,0.0d,0.0d]}
particle minecraft:splash ~ ~0.2 ~ 0.7 0.1 0.7 0.1 30
playsound last_ember:creature.alghoul.bodyfall hostile @a[distance=..64] ~ ~ ~ 1.4 0.8
