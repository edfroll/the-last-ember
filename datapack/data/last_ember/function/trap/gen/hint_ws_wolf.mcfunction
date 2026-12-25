# generated: hints of ws_wolf (at the trap, a player is near)
execute positioned -705 72 -19 if entity @a[x=-708,y=71,z=-22,dx=6,dy=5,dz=6] unless entity @a[x=-706,y=72,z=-20,dx=2,dy=2,dz=2] run playsound minecraft:block.azalea_leaves.step block @a[distance=..14] ~ ~ ~ 0.6 0.6
execute if score #ws_wolf_st le.tr matches 0 if predicate last_ember:chance_30 in minecraft:overworld positioned -705 72 -19 run particle minecraft:falling_dust{block_state:"minecraft:rooted_dirt"} ~ ~1.5 ~ 0.8 0 0.8 0 1 normal
