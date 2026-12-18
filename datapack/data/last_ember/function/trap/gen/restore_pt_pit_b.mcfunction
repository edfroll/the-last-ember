execute in minecraft:overworld run fill -357 88 -68 -355 88 -66 minecraft:rooted_dirt replace minecraft:air
execute in minecraft:overworld run setblock -355 89 -68 minecraft:leaf_litter[segment_amount=4] keep
execute in minecraft:overworld run setblock -356 89 -68 minecraft:moss_carpet keep
execute in minecraft:overworld run setblock -357 89 -68 minecraft:leaf_litter[segment_amount=4] keep
execute in minecraft:overworld run setblock -355 89 -67 minecraft:moss_carpet keep
execute in minecraft:overworld run setblock -356 89 -67 minecraft:moss_carpet keep
execute in minecraft:overworld run setblock -357 89 -67 minecraft:moss_carpet keep
execute in minecraft:overworld run setblock -355 89 -66 minecraft:moss_carpet keep
execute in minecraft:overworld run setblock -356 89 -66 minecraft:moss_carpet keep
execute in minecraft:overworld run setblock -357 89 -66 minecraft:moss_carpet keep
scoreboard players set #pt_pit_b_st le.tr 0
scoreboard players set #pt_pit_b_t le.tr 0
execute in minecraft:overworld positioned -356 88 -67 run playsound minecraft:block.moss.place block @a[distance=..16] ~ ~ ~ 1 0.8
