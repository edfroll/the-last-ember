# generated: hints of ws_pit_f (at the trap, a player is near)
execute positioned -762 71 -240 if entity @a[x=-765,y=70,z=-243,dx=6,dy=5,dz=6] unless entity @a[x=-763,y=71,z=-241,dx=2,dy=2,dz=2] run playsound minecraft:block.azalea_leaves.step block @a[distance=..14] ~ ~ ~ 0.6 0.6
execute if score #ws_pit_f_st le.tr matches 0 if predicate last_ember:chance_30 in minecraft:overworld positioned -762 71 -240 run particle minecraft:falling_dust{block_state:"minecraft:gravel"} ~ ~1.5 ~ 0.8 0 0.8 0 1 normal
