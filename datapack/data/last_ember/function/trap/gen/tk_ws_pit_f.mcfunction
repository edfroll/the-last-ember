# generated: one tick of ws_pit_f
execute if score #ws_pit_f_st le.tr matches 3 in minecraft:overworld unless loaded -762 71 -240 run return run scoreboard players add #ws_pit_f_t le.tr 20
scoreboard players set #any le.tr 1
scoreboard players add #ws_pit_f_t le.tr 1
execute if score #ws_pit_f_t le.tr matches 1 in minecraft:overworld positioned -762 71 -240 run particle minecraft:block{block_state:"minecraft:rooted_dirt"} ~ ~1 ~ 1 0.2 1 0.05 20 force
execute if score #ws_pit_f_t le.tr matches 10 run execute in minecraft:overworld run setblock -763 72 -241 minecraft:air
execute if score #ws_pit_f_t le.tr matches 10 run execute in minecraft:overworld run setblock -763 72 -240 minecraft:air
execute if score #ws_pit_f_t le.tr matches 10 run execute in minecraft:overworld run setblock -762 72 -241 minecraft:air
execute if score #ws_pit_f_t le.tr matches 10 run execute in minecraft:overworld run setblock -761 72 -240 minecraft:air
execute if score #ws_pit_f_t le.tr matches 10 run execute in minecraft:overworld run setblock -761 72 -239 minecraft:air
execute if score #ws_pit_f_t le.tr matches 10 run execute in minecraft:overworld run fill -763 71 -241 -761 71 -239 minecraft:air replace minecraft:rooted_dirt
execute if score #ws_pit_f_t le.tr matches 10 in minecraft:overworld positioned -762 71 -240 run playsound minecraft:block.moss.break block @a[distance=..16] ~ ~ ~ 1.2 0.6
execute if score #ws_pit_f_t le.tr matches 10 if score #ws_pit_f_ow le.tr matches 0 run function last_ember:trap/gen/owner_ws_pit_f
execute if score #ws_pit_f_t le.tr matches 10 run scoreboard players set #ws_pit_f_st le.tr 3
execute if score #ws_pit_f_t le.tr matches 10 run scoreboard players set #ws_pit_f_t le.tr 11
execute if score #ws_pit_f_t le.tr matches 1210.. if score #ws_pit_f_st le.tr matches 3 in minecraft:overworld if loaded -763 71 -241 if loaded -763 71 -240 unless entity @a[x=-763,y=59,z=-241,dx=2,dy=17,dz=2] run function last_ember:trap/gen/restore_ws_pit_f
