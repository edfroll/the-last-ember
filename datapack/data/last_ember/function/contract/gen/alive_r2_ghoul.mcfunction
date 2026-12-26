# generated: as the main monster of r2_ghoul, every second
scoreboard players set #r2_ghoul_gn le.ct 0
execute if score @s le.ls matches 2 as @a[gamemode=!spectator,gamemode=!creative,distance=..24] run function last_ember:contract/gen/part_r2_ghoul
execute if score @s le.ls matches 2 if score #r2_ghoul_s le.ct matches 2..3 run function last_ember:contract/gen/fight_r2_ghoul
execute in minecraft:overworld positioned -1272 61 158 unless entity @a[gamemode=!spectator,gamemode=!creative,distance=..48] run return run function last_ember:contract/gen/return_r2_ghoul
execute unless predicate last_ember:night run return run function last_ember:contract/gen/dawn_r2_ghoul
execute if score #online le.ct matches ..1 unless entity @a[gamemode=!spectator,gamemode=!creative,distance=..24] run return run function last_ember:contract/gen/return_r2_ghoul
# (no ritual)
# -
# -
execute if score @s le.ls matches 0 if entity @a[gamemode=!spectator,gamemode=!creative,distance=..40] if predicate last_ember:chance_30 run playsound last_ember:creature.alghoul.calm_growl hostile @a[distance=..40] ~ ~ ~ 1.2 0.8
