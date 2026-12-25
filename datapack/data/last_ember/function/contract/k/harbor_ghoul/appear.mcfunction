# generated (tools/build/hunt_dp.py): le.ls 1: it comes up from the deep
scoreboard players add @s le.hut 2
execute if score @s le.hut matches 2 run function last_ember:contract/k/harbor_ghoul/deep
execute positioned ~ 63 ~ run particle minecraft:bubble_pop ~ ~0.05 ~ 0.7 0.05 0.7 0.02 4 force @a[distance=..48]
execute if score @s le.hut matches 10 positioned ~ 63 ~ run playsound last_ember:creature.alghoul.breath hostile @a[distance=..64] ~ ~ ~ 2 0.8
execute if score @s le.hut matches 22..40 run scoreboard players add #g_y le.hun 33
execute if score @s le.hut matches 22..40 run function last_ember:contract/k/harbor_ghoul/put
execute if score @s le.hut matches 40 positioned ~ 63 ~ run function last_ember:contract/k/harbor_ghoul/splash
execute if score @s le.hut matches 42.. run playsound last_ember:creature.alghoul.appear hostile @a[distance=..64] ~ ~ ~ 2.2 0.8
execute if score @s le.hut matches 42.. run function last_ember:contract/k/harbor_ghoul/awake
return 1
