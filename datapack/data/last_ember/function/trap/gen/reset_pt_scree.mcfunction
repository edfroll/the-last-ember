# generated: pt_scree back to the start
scoreboard players set #pt_scree_st le.tr 0
scoreboard players set #pt_scree_t le.tr 0
scoreboard players set #pt_scree_cd le.tr 0
execute in minecraft:overworld run fill 30 87 -225 31 87 -223 minecraft:coarse_dirt replace minecraft:air
execute in minecraft:overworld run kill @e[type=minecraft:falling_block,tag=le.trap_fb]
