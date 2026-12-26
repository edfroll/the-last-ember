# generated: one tick of climb_ledge_6
execute if score #climb_ledge_6_st le.tr matches 3 in minecraft:overworld unless loaded -1104 112 -94 run return run scoreboard players add #climb_ledge_6_t le.tr 20
scoreboard players set #any le.tr 1
scoreboard players add #climb_ledge_6_t le.tr 1
execute if score #climb_ledge_6_t le.tr matches 1 in minecraft:overworld positioned -1104 112 -94 run playsound minecraft:block.gravel.break block @a[distance=..16] ~ ~ ~ 1.2 0.5
execute if score #climb_ledge_6_t le.tr matches 1 in minecraft:overworld positioned -1104 112 -94 run particle minecraft:block{block_state:"minecraft:cracked_stone_bricks"} ~ ~1.1 ~ 1.5 0.1 2.0 0.05 12 force
execute if score #climb_ledge_6_t le.tr matches 5 in minecraft:overworld positioned -1104 112 -94 run particle minecraft:block{block_state:"minecraft:cracked_stone_bricks"} ~ ~1.1 ~ 1.5 0.1 2.0 0.05 12 force
execute if score #climb_ledge_6_t le.tr matches 10 in minecraft:overworld positioned -1104 112 -94 run particle minecraft:block{block_state:"minecraft:cracked_stone_bricks"} ~ ~1.1 ~ 1.5 0.1 2.0 0.05 12 force
execute if score #climb_ledge_6_t le.tr matches 15 in minecraft:overworld positioned -1104 112 -94 run particle minecraft:block{block_state:"minecraft:cracked_stone_bricks"} ~ ~1.1 ~ 1.5 0.1 2.0 0.05 12 force
execute if score #climb_ledge_6_t le.tr matches 20 run function last_ember:trap/gen/drop_climb_ledge_6
execute if score #climb_ledge_6_t le.tr matches 45 run execute in minecraft:overworld run kill @e[type=minecraft:falling_block,tag=le.trap_fb]
execute if score #climb_ledge_6_t le.tr matches 46.. if score #climb_ledge_6_st le.tr matches 1 run scoreboard players set #climb_ledge_6_st le.tr 3
# (the waiting state counts the ticks)
execute if score #climb_ledge_6_t le.tr matches 1250.. if score #climb_ledge_6_st le.tr matches 3 in minecraft:overworld if loaded -1105 112 -95 if loaded -1104 112 -95 unless entity @a[x=-1106,y=111,z=-96,dx=4,dy=5,dz=5] run function last_ember:trap/gen/restore_climb_ledge_6
