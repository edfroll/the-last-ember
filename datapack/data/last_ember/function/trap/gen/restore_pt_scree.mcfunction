execute in minecraft:overworld run fill 30 87 -225 31 87 -223 minecraft:coarse_dirt replace minecraft:air
scoreboard players set #pt_scree_st le.tr 0
scoreboard players set #pt_scree_t le.tr 0
execute in minecraft:overworld positioned 30 87 -224 run playsound minecraft:block.stone.place block @a[distance=..16] ~ ~ ~ 1 0.8
