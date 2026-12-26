# generated: one tick of ws_wolf
execute if score #ws_wolf_st le.tr matches 3 in minecraft:overworld unless loaded -705 72 -19 run return run scoreboard players add #ws_wolf_t le.tr 20
scoreboard players set #any le.tr 1
scoreboard players add #ws_wolf_t le.tr 1
execute if score #ws_wolf_t le.tr matches 1 in minecraft:overworld positioned -705 72 -19 run particle minecraft:block{block_state:"minecraft:rooted_dirt"} ~ ~1 ~ 1 0.2 1 0.05 20 force
execute if score #ws_wolf_t le.tr matches 10 run execute in minecraft:overworld run setblock -704 73 -20 minecraft:air
execute if score #ws_wolf_t le.tr matches 10 run execute in minecraft:overworld run setblock -705 73 -20 minecraft:air
execute if score #ws_wolf_t le.tr matches 10 run execute in minecraft:overworld run setblock -704 73 -19 minecraft:air
execute if score #ws_wolf_t le.tr matches 10 run execute in minecraft:overworld run setblock -705 73 -19 minecraft:air
execute if score #ws_wolf_t le.tr matches 10 run execute in minecraft:overworld run setblock -706 73 -19 minecraft:air
execute if score #ws_wolf_t le.tr matches 10 run execute in minecraft:overworld run setblock -705 73 -18 minecraft:air
execute if score #ws_wolf_t le.tr matches 10 run execute in minecraft:overworld run setblock -706 73 -18 minecraft:air
execute if score #ws_wolf_t le.tr matches 10 run execute in minecraft:overworld run fill -706 72 -20 -704 72 -18 minecraft:air replace minecraft:rooted_dirt
execute if score #ws_wolf_t le.tr matches 10 in minecraft:overworld positioned -705 72 -19 run playsound minecraft:block.moss.break block @a[distance=..16] ~ ~ ~ 1.2 0.6
execute if score #ws_wolf_t le.tr matches 10 if score #ws_wolf_ow le.tr matches 0 run function last_ember:trap/gen/owner_ws_wolf
execute if score #ws_wolf_t le.tr matches 10 run scoreboard players set #ws_wolf_st le.tr 3
execute if score #ws_wolf_t le.tr matches 10 run scoreboard players set #ws_wolf_t le.tr 11
execute if score #ws_wolf_t le.tr matches 1210.. if score #ws_wolf_st le.tr matches 3 in minecraft:overworld if loaded -706 72 -20 if loaded -704 72 -20 unless entity @a[x=-706,y=68,z=-20,dx=2,dy=9,dz=2] run function last_ember:trap/gen/restore_ws_wolf
