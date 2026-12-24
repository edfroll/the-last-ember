# generated: climb_ledge_12 back to the start
scoreboard players set #climb_ledge_12_st le.tr 0
scoreboard players set #climb_ledge_12_t le.tr 0
scoreboard players set #climb_ledge_12_cd le.tr 0
execute in minecraft:overworld run fill -1087 151 -96 -1085 151 -93 minecraft:cracked_stone_bricks replace minecraft:air
execute in minecraft:overworld run kill @e[type=minecraft:falling_block,tag=le.trap_fb]
