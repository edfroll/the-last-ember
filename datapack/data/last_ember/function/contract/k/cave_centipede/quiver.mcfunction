# generated (tools/build/hunt_dp.py): small stones tremble
particle minecraft:block{block_state:"minecraft:gravel"} ~ ~0.05 ~ 1.4 0.02 1.4 0.05 14
execute as @a[gamemode=!spectator,gamemode=!creative,distance=..16] at @s run particle minecraft:block{block_state:"minecraft:gravel"} ~ ~0.05 ~ 1 0.02 1 0.03 6 normal @s
