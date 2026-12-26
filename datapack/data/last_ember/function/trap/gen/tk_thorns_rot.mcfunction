# generated: one tick of thorns_rot
execute if score #thorns_rot_st le.tr matches 3 in minecraft:overworld unless loaded -1026 264 -185 run return run scoreboard players add #thorns_rot_t le.tr 20
scoreboard players set #any le.tr 1
scoreboard players add #thorns_rot_t le.tr 1
execute if score #thorns_rot_t le.tr matches 1 in minecraft:overworld positioned -1026 264 -185 run playsound minecraft:block.gravel.break block @a[distance=..16] ~ ~ ~ 1.2 0.5
execute if score #thorns_rot_t le.tr matches 1 in minecraft:overworld positioned -1026 264 -185 run particle minecraft:block{block_state:"minecraft:cracked_polished_blackstone_bricks"} ~ ~1.1 ~ 1.5 0.1 1.5 0.05 12 force
execute if score #thorns_rot_t le.tr matches 5 in minecraft:overworld positioned -1026 264 -185 run particle minecraft:block{block_state:"minecraft:cracked_polished_blackstone_bricks"} ~ ~1.1 ~ 1.5 0.1 1.5 0.05 12 force
execute if score #thorns_rot_t le.tr matches 10 in minecraft:overworld positioned -1026 264 -185 run particle minecraft:block{block_state:"minecraft:cracked_polished_blackstone_bricks"} ~ ~1.1 ~ 1.5 0.1 1.5 0.05 12 force
execute if score #thorns_rot_t le.tr matches 15 in minecraft:overworld positioned -1026 264 -185 run particle minecraft:block{block_state:"minecraft:cracked_polished_blackstone_bricks"} ~ ~1.1 ~ 1.5 0.1 1.5 0.05 12 force
execute if score #thorns_rot_t le.tr matches 20 run function last_ember:trap/gen/drop_thorns_rot
execute if score #thorns_rot_t le.tr matches 45 run execute in minecraft:overworld run kill @e[type=minecraft:falling_block,tag=le.trap_fb]
execute if score #thorns_rot_t le.tr matches 46.. if score #thorns_rot_st le.tr matches 1 run scoreboard players set #thorns_rot_st le.tr 3
# (the waiting state counts the ticks)
execute if score #thorns_rot_t le.tr matches 1250.. if score #thorns_rot_st le.tr matches 3 in minecraft:overworld if loaded -1027 264 -184 unless entity @a[x=-1028,y=263,z=-187,dx=4,dy=5,dz=4] run function last_ember:trap/gen/restore_thorns_rot
