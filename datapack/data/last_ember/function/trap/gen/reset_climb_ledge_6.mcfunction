# generated: climb_ledge_6 back to the start
scoreboard players set #climb_ledge_6_st le.tr 0
scoreboard players set #climb_ledge_6_t le.tr 0
scoreboard players set #climb_ledge_6_cd le.tr 0
execute in minecraft:overworld run fill -1105 112 -95 -1103 112 -92 minecraft:cracked_stone_bricks replace minecraft:air
execute in minecraft:overworld run kill @e[type=minecraft:falling_block,tag=le.trap_fb]
