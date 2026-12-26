# generated: one tick of pt_pit_a
execute if score #pt_pit_a_st le.tr matches 3 in minecraft:overworld unless loaded -150 82 -190 run return run scoreboard players add #pt_pit_a_t le.tr 20
scoreboard players set #any le.tr 1
scoreboard players add #pt_pit_a_t le.tr 1
execute if score #pt_pit_a_t le.tr matches 1 in minecraft:overworld positioned -150 82 -190 run particle minecraft:block{block_state:"minecraft:rooted_dirt"} ~ ~1 ~ 1 0.2 1 0.05 20 force
execute if score #pt_pit_a_t le.tr matches 10 run execute in minecraft:overworld run setblock -151 83 -189 minecraft:air
execute if score #pt_pit_a_t le.tr matches 10 run execute in minecraft:overworld run setblock -150 83 -189 minecraft:air
execute if score #pt_pit_a_t le.tr matches 10 run execute in minecraft:overworld run setblock -149 83 -189 minecraft:air
execute if score #pt_pit_a_t le.tr matches 10 run execute in minecraft:overworld run setblock -151 83 -190 minecraft:air
execute if score #pt_pit_a_t le.tr matches 10 run execute in minecraft:overworld run setblock -150 83 -190 minecraft:air
execute if score #pt_pit_a_t le.tr matches 10 run execute in minecraft:overworld run setblock -149 83 -190 minecraft:air
execute if score #pt_pit_a_t le.tr matches 10 run execute in minecraft:overworld run setblock -151 83 -191 minecraft:air
execute if score #pt_pit_a_t le.tr matches 10 run execute in minecraft:overworld run setblock -150 83 -191 minecraft:air
execute if score #pt_pit_a_t le.tr matches 10 run execute in minecraft:overworld run setblock -149 83 -191 minecraft:air
execute if score #pt_pit_a_t le.tr matches 10 run execute in minecraft:overworld run fill -151 82 -191 -149 82 -189 minecraft:air replace minecraft:rooted_dirt
execute if score #pt_pit_a_t le.tr matches 10 in minecraft:overworld positioned -150 82 -190 run playsound minecraft:block.moss.break block @a[distance=..16] ~ ~ ~ 1.2 0.6
execute if score #pt_pit_a_t le.tr matches 10 if score #pt_pit_a_ow le.tr matches 0 run function last_ember:trap/gen/owner_pt_pit_a
execute if score #pt_pit_a_t le.tr matches 10 run scoreboard players set #pt_pit_a_st le.tr 3
execute if score #pt_pit_a_t le.tr matches 10 run scoreboard players set #pt_pit_a_t le.tr 11
execute if score #pt_pit_a_t le.tr matches 1210.. if score #pt_pit_a_st le.tr matches 3 in minecraft:overworld if loaded -151 82 -191 unless entity @a[x=-151,y=71,z=-191,dx=2,dy=16,dz=2] run function last_ember:trap/gen/restore_pt_pit_a
