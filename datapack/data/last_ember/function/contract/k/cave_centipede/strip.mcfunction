# generated (tools/build/hunt_dp.py): the strip of crumbs that runs over the floor
execute positioned ~ 62 ~ run particle minecraft:block{block_state:"minecraft:coarse_dirt"} ~ ~0.05 ~ 0.35 0.03 0.35 0.08 7 force @a[distance=..32]
execute if score #x le.hun matches 0..1 positioned ~ 62 ~ run particle minecraft:dust_plume ~ ~0.1 ~ 0.3 0.05 0.3 0.01 3 force @a[distance=..32]
