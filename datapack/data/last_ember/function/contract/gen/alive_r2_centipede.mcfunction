# generated: as the main monster of r2_centipede, every second
scoreboard players set #r2_centipede_gn le.ct 0
execute if score @s le.ls matches 2 as @a[gamemode=!spectator,gamemode=!creative,distance=..24] run function last_ember:contract/gen/part_r2_centipede
execute if score @s le.ls matches 2 if score #r2_centipede_s le.ct matches 2..3 run function last_ember:contract/gen/fight_r2_centipede
execute in minecraft:overworld positioned -854 62 -236 unless entity @a[gamemode=!spectator,gamemode=!creative,distance=..48] run return run function last_ember:contract/gen/return_r2_centipede
execute if score #online le.ct matches ..1 unless entity @a[gamemode=!spectator,gamemode=!creative,distance=..24] run return run function last_ember:contract/gen/return_r2_centipede
# (no ritual)
# -
# -
# (its own sounds)
