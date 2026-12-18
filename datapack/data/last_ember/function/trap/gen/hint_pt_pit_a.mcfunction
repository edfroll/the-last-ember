# generated: hints of pt_pit_a (at the trap, a player is near)
execute positioned -150 82 -190 if entity @a[x=-153,y=81,z=-193,dx=6,dy=5,dz=6] unless entity @a[x=-151,y=82,z=-191,dx=2,dy=2,dz=2] run playsound minecraft:block.azalea_leaves.step block @a[distance=..14] ~ ~ ~ 0.6 0.6
execute if score #pt_pit_a_st le.tr matches 0 if predicate last_ember:chance_30 in minecraft:overworld positioned -150 82 -190 run particle minecraft:falling_dust{block_state:"minecraft:dirt_path"} ~ ~1.5 ~ 0.8 0 0.8 0 1 normal
