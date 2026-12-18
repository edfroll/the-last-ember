# generated: hints of pt_pit_b (at the trap, a player is near)
execute positioned -356 88 -67 if entity @a[x=-359,y=87,z=-70,dx=6,dy=5,dz=6] unless entity @a[x=-357,y=88,z=-68,dx=2,dy=2,dz=2] run playsound minecraft:block.azalea_leaves.step block @a[distance=..14] ~ ~ ~ 0.6 0.6
execute if score #pt_pit_b_st le.tr matches 0 if predicate last_ember:chance_30 in minecraft:overworld positioned -356 88 -67 run particle minecraft:falling_dust{block_state:"minecraft:dirt_path"} ~ ~1.5 ~ 0.8 0 0.8 0 1 normal
