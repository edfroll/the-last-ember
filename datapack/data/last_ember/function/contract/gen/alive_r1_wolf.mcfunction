# generated: as the main monster of r1_wolf, every second
scoreboard players set #r1_wolf_gn le.ct 0
execute if score @s le.ls matches 2 as @a[gamemode=!spectator,gamemode=!creative,distance=..24] run function last_ember:contract/gen/part_r1_wolf
execute if score @s le.ls matches 2 if score #r1_wolf_s le.ct matches 2..3 run function last_ember:contract/gen/fight_r1_wolf
execute in minecraft:overworld positioned 117 75 -483 unless entity @a[gamemode=!spectator,gamemode=!creative,distance=..48] run return run function last_ember:contract/gen/return_r1_wolf
execute unless predicate last_ember:night unless entity @a[gamemode=!spectator,gamemode=!creative,distance=..24] run return run function last_ember:contract/gen/return_r1_wolf
execute if score #online le.ct matches ..1 unless entity @a[gamemode=!spectator,gamemode=!creative,distance=..24] run return run function last_ember:contract/gen/return_r1_wolf
execute if score @s le.ls matches 2 if score #r1_wolf_rs le.ct matches 1.. run function last_ember:contract/gen/rit_r1_wolf
execute if score #r1_wolf_rs le.ct matches 0 run function last_ember:contract/gen/rit_try_r1_wolf
# -
execute if score @s le.ls matches 0 if entity @a[gamemode=!spectator,gamemode=!creative,distance=..40] if predicate last_ember:chance_30 run playsound last_ember:creature.wild_dog.growl hostile @a[distance=..40] ~ ~ ~ 1.2 0.8
