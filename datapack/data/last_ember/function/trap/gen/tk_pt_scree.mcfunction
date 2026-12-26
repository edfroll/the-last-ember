# generated: one tick of pt_scree
execute if score #pt_scree_st le.tr matches 3 in minecraft:overworld unless loaded 30 87 -224 run return run scoreboard players add #pt_scree_t le.tr 20
scoreboard players set #any le.tr 1
scoreboard players add #pt_scree_t le.tr 1
execute if score #pt_scree_t le.tr matches 1 in minecraft:overworld positioned 30 87 -224 run playsound minecraft:block.gravel.break block @a[distance=..16] ~ ~ ~ 1.2 0.5
execute if score #pt_scree_t le.tr matches 1 in minecraft:overworld positioned 30 87 -224 run particle minecraft:block{block_state:"minecraft:coarse_dirt"} ~ ~1.1 ~ 1.0 0.1 1.5 0.05 12 force
execute if score #pt_scree_t le.tr matches 5 in minecraft:overworld positioned 30 87 -224 run particle minecraft:block{block_state:"minecraft:coarse_dirt"} ~ ~1.1 ~ 1.0 0.1 1.5 0.05 12 force
execute if score #pt_scree_t le.tr matches 10 in minecraft:overworld positioned 30 87 -224 run particle minecraft:block{block_state:"minecraft:coarse_dirt"} ~ ~1.1 ~ 1.0 0.1 1.5 0.05 12 force
execute if score #pt_scree_t le.tr matches 15 in minecraft:overworld positioned 30 87 -224 run particle minecraft:block{block_state:"minecraft:coarse_dirt"} ~ ~1.1 ~ 1.0 0.1 1.5 0.05 12 force
execute if score #pt_scree_t le.tr matches 20 run function last_ember:trap/gen/drop_pt_scree
execute if score #pt_scree_t le.tr matches 45 run execute in minecraft:overworld run kill @e[type=minecraft:falling_block,tag=le.trap_fb]
execute if score #pt_scree_t le.tr matches 46.. if score #pt_scree_st le.tr matches 1 run scoreboard players set #pt_scree_st le.tr 3
# (the waiting state counts the ticks)
execute if score #pt_scree_t le.tr matches 1250.. if score #pt_scree_st le.tr matches 3 in minecraft:overworld if loaded 30 87 -225 if loaded 30 87 -224 unless entity @a[x=29,y=86,z=-226,dx=3,dy=5,dz=4] run function last_ember:trap/gen/restore_pt_scree
