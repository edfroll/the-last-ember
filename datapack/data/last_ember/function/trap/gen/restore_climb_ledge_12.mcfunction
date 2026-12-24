execute in minecraft:overworld run fill -1087 151 -96 -1085 151 -93 minecraft:cracked_stone_bricks replace minecraft:air
scoreboard players set #climb_ledge_12_st le.tr 0
scoreboard players set #climb_ledge_12_t le.tr 0
execute in minecraft:overworld positioned -1086 151 -95 run playsound minecraft:block.stone.place block @a[distance=..16] ~ ~ ~ 1 0.8
