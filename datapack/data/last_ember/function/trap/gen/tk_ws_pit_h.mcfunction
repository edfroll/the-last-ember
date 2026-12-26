# generated: one tick of ws_pit_h
execute if score #ws_pit_h_st le.tr matches 3 in minecraft:overworld unless loaded -1116 72 161 run return run scoreboard players add #ws_pit_h_t le.tr 20
scoreboard players set #any le.tr 1
scoreboard players add #ws_pit_h_t le.tr 1
execute if score #ws_pit_h_t le.tr matches 1 in minecraft:overworld positioned -1116 72 161 run particle minecraft:block{block_state:"minecraft:rooted_dirt"} ~ ~1 ~ 1 0.2 1 0.05 20 force
execute if score #ws_pit_h_t le.tr matches 10 run execute in minecraft:overworld run setblock -1117 73 161 minecraft:air
execute if score #ws_pit_h_t le.tr matches 10 run execute in minecraft:overworld run setblock -1116 73 160 minecraft:air
execute if score #ws_pit_h_t le.tr matches 10 run execute in minecraft:overworld run setblock -1116 73 161 minecraft:air
execute if score #ws_pit_h_t le.tr matches 10 run execute in minecraft:overworld run setblock -1116 73 162 minecraft:air
execute if score #ws_pit_h_t le.tr matches 10 run execute in minecraft:overworld run setblock -1115 73 160 minecraft:air
execute if score #ws_pit_h_t le.tr matches 10 run execute in minecraft:overworld run setblock -1115 73 161 minecraft:air
execute if score #ws_pit_h_t le.tr matches 10 run execute in minecraft:overworld run fill -1117 72 160 -1115 72 162 minecraft:air replace minecraft:rooted_dirt
execute if score #ws_pit_h_t le.tr matches 10 in minecraft:overworld positioned -1116 72 161 run playsound minecraft:block.moss.break block @a[distance=..16] ~ ~ ~ 1.2 0.6
execute if score #ws_pit_h_t le.tr matches 10 if score #ws_pit_h_ow le.tr matches 0 run function last_ember:trap/gen/owner_ws_pit_h
execute if score #ws_pit_h_t le.tr matches 10 run scoreboard players set #ws_pit_h_st le.tr 3
execute if score #ws_pit_h_t le.tr matches 10 run scoreboard players set #ws_pit_h_t le.tr 11
execute if score #ws_pit_h_t le.tr matches 1210.. if score #ws_pit_h_st le.tr matches 3 in minecraft:overworld if loaded -1117 72 160 unless entity @a[x=-1117,y=60,z=160,dx=2,dy=17,dz=2] run function last_ember:trap/gen/restore_ws_pit_h
