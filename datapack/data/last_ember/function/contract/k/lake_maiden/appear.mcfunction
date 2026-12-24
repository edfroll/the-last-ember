# generated (tools/build/hunt_dp.py): le.ls 1: a head over the water, it swims, it stops
scoreboard players add @s le.hut 2
execute if score @s le.hut matches 2 run function last_ember:contract/k/lake_maiden/show
execute if score @s le.hut matches 2 run tag @p[gamemode=!spectator,gamemode=!creative,distance=..48] add le.htm
execute if score @s le.hut matches 2 run playsound last_ember:creature.water_hag.emerge hostile @a[distance=..64] ~ ~ ~ 1.6 1.1
execute if score @s le.hut matches 20..60 if entity @a[tag=le.htm] facing entity @p[tag=le.htm] feet rotated ~ 0 run function last_ember:contract/k/lake_maiden/go8
execute positioned ~ 52.95 ~ run particle minecraft:bubble_pop ~ ~ ~ 0.5 0 0.5 0.01 1 force @a[distance=..48]
execute at @s run function last_ember:contract/k/lake_maiden/level
execute if score @s le.hut matches 62 run playsound last_ember:sfx.mind.cry hostile @a[distance=..64] ~ ~ ~ 2.4 0.6
execute if score @s le.hut matches 90.. run function last_ember:contract/k/lake_maiden/awake
return 1
