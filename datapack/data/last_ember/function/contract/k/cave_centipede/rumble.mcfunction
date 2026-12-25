# generated (tools/build/hunt_dp.py): le.hus 3: under one's feet
execute positioned ~ 62 ~ run particle minecraft:block{block_state:"minecraft:coarse_dirt"} ~ ~0.1 ~ 0.9 0.1 0.9 0.2 14 force @a[distance=..32]
execute positioned ~ 62 ~ run particle minecraft:dust_plume ~ ~0.1 ~ 0.8 0.05 0.8 0.03 4 force @a[distance=..32]
execute if score @s le.hut matches 20.. run function last_ember:contract/k/cave_centipede/surface
