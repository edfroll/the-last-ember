execute in minecraft:overworld run fill -1105 112 -95 -1103 112 -92 minecraft:cracked_stone_bricks replace minecraft:air
scoreboard players set #climb_ledge_6_st le.tr 0
scoreboard players set #climb_ledge_6_t le.tr 0
execute in minecraft:overworld positioned -1104 112 -94 run playsound minecraft:block.stone.place block @a[distance=..16] ~ ~ ~ 1 0.8
