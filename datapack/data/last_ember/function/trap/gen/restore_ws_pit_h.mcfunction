execute in minecraft:overworld run fill -1117 72 160 -1115 72 162 minecraft:rooted_dirt replace minecraft:air
execute in minecraft:overworld run setblock -1117 73 161 minecraft:leaf_litter[facing=north,segment_amount=4] keep
execute in minecraft:overworld run setblock -1116 73 160 minecraft:leaf_litter[facing=south,segment_amount=3] keep
execute in minecraft:overworld run setblock -1116 73 161 minecraft:leaf_litter[facing=east,segment_amount=4] keep
execute in minecraft:overworld run setblock -1116 73 162 minecraft:leaf_litter[facing=east,segment_amount=4] keep
execute in minecraft:overworld run setblock -1115 73 160 minecraft:leaf_litter[facing=east,segment_amount=3] keep
execute in minecraft:overworld run setblock -1115 73 161 minecraft:leaf_litter[facing=north,segment_amount=4] keep
scoreboard players set #ws_pit_h_st le.tr 0
scoreboard players set #ws_pit_h_t le.tr 0
execute in minecraft:overworld positioned -1116 72 161 run playsound minecraft:block.moss.place block @a[distance=..16] ~ ~ ~ 1 0.8
