execute in minecraft:overworld run fill -706 72 -20 -704 72 -18 minecraft:rooted_dirt replace minecraft:air
execute in minecraft:overworld run setblock -704 73 -20 minecraft:leaf_litter[facing=north,segment_amount=4] keep
execute in minecraft:overworld run setblock -705 73 -20 minecraft:moss_carpet keep
execute in minecraft:overworld run setblock -704 73 -19 minecraft:leaf_litter[facing=north,segment_amount=4] keep
execute in minecraft:overworld run setblock -705 73 -19 minecraft:moss_carpet keep
execute in minecraft:overworld run setblock -706 73 -19 minecraft:moss_carpet keep
execute in minecraft:overworld run setblock -705 73 -18 minecraft:leaf_litter[facing=west,segment_amount=2] keep
execute in minecraft:overworld run setblock -706 73 -18 minecraft:moss_carpet keep
scoreboard players set #ws_wolf_st le.tr 0
scoreboard players set #ws_wolf_t le.tr 0
execute in minecraft:overworld positioned -705 72 -19 run playsound minecraft:block.moss.place block @a[distance=..16] ~ ~ ~ 1 0.8
