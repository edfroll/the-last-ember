# generated: thorns_rot back to the start
scoreboard players set #thorns_rot_st le.tr 0
scoreboard players set #thorns_rot_t le.tr 0
scoreboard players set #thorns_rot_cd le.tr 0
execute in minecraft:overworld run fill -1027 264 -186 -1025 264 -184 minecraft:cracked_polished_blackstone_bricks replace minecraft:air
execute in minecraft:overworld run kill @e[type=minecraft:falling_block,tag=le.trap_fb]
