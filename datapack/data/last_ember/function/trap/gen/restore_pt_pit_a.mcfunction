execute in minecraft:overworld run fill -151 82 -191 -149 82 -189 minecraft:rooted_dirt replace minecraft:air
execute in minecraft:overworld run setblock -151 83 -189 minecraft:leaf_litter[segment_amount=3] keep
execute in minecraft:overworld run setblock -150 83 -189 minecraft:moss_carpet keep
execute in minecraft:overworld run setblock -149 83 -189 minecraft:moss_carpet keep
execute in minecraft:overworld run setblock -151 83 -190 minecraft:moss_carpet keep
execute in minecraft:overworld run setblock -150 83 -190 minecraft:leaf_litter[segment_amount=4] keep
execute in minecraft:overworld run setblock -149 83 -190 minecraft:moss_carpet keep
execute in minecraft:overworld run setblock -151 83 -191 minecraft:moss_carpet keep
execute in minecraft:overworld run setblock -150 83 -191 minecraft:moss_carpet keep
execute in minecraft:overworld run setblock -149 83 -191 minecraft:leaf_litter[segment_amount=3] keep
scoreboard players set #pt_pit_a_st le.tr 0
scoreboard players set #pt_pit_a_t le.tr 0
execute in minecraft:overworld positioned -150 82 -190 run playsound minecraft:block.moss.place block @a[distance=..16] ~ ~ ~ 1 0.8
