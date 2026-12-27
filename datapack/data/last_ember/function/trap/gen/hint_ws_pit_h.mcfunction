# generated: hints of ws_pit_h (at the trap, a player is near)
execute positioned -1116 72 161 if entity @a[x=-1119,y=71,z=158,dx=6,dy=5,dz=6] unless entity @a[x=-1117,y=72,z=160,dx=2,dy=2,dz=2] run playsound minecraft:block.azalea_leaves.step block @a[distance=..14] ~ ~ ~ 0.6 0.6
execute if score #ws_pit_h_st le.tr matches 0 if predicate last_ember:chance_30 in minecraft:overworld positioned -1116 72 161 run particle minecraft:falling_dust{block_state:"minecraft:sand"} ~ ~1.5 ~ 0.8 0 0.8 0 1 normal
