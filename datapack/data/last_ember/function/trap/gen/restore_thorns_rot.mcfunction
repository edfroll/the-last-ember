execute in minecraft:overworld run fill -1027 264 -186 -1025 264 -184 minecraft:cracked_polished_blackstone_bricks replace minecraft:air
scoreboard players set #thorns_rot_st le.tr 0
scoreboard players set #thorns_rot_t le.tr 0
execute in minecraft:overworld positioned -1026 264 -185 run playsound minecraft:block.stone.place block @a[distance=..16] ~ ~ ~ 1 0.8
