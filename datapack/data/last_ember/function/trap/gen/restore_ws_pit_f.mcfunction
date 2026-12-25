execute in minecraft:overworld run fill -763 71 -241 -761 71 -239 minecraft:rooted_dirt replace minecraft:air
execute in minecraft:overworld run setblock -763 72 -241 minecraft:leaf_litter[facing=south,segment_amount=3] keep
execute in minecraft:overworld run setblock -763 72 -240 minecraft:leaf_litter[facing=north,segment_amount=3] keep
execute in minecraft:overworld run setblock -762 72 -241 minecraft:leaf_litter[facing=west,segment_amount=2] keep
execute in minecraft:overworld run setblock -761 72 -240 minecraft:leaf_litter[facing=east,segment_amount=2] keep
execute in minecraft:overworld run setblock -761 72 -239 minecraft:leaf_litter[facing=south,segment_amount=3] keep
scoreboard players set #ws_pit_f_st le.tr 0
scoreboard players set #ws_pit_f_t le.tr 0
execute in minecraft:overworld positioned -762 71 -240 run playsound minecraft:block.moss.place block @a[distance=..16] ~ ~ ~ 1 0.8
