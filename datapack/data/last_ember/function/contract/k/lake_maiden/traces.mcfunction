# generated (tools/build/hunt_dp.py): what is left of her in the dark: drops, rings on the water
execute positioned ~ 52 ~ if block ~ ~ ~ minecraft:water positioned ~ 52.95 ~ run particle minecraft:bubble_pop ~ ~ ~ 0.5 0 0.5 0.01 3 force @a[distance=..32]
execute positioned ~ 52 ~ if block ~ ~ ~ minecraft:water positioned ~ 52.95 ~ run particle minecraft:splash ~ ~ ~ 0.35 0 0.35 0 3 force @a[distance=..32]
execute positioned ~ 52 ~ unless block ~ ~ ~ minecraft:water positioned ~ 53.05 ~ run particle minecraft:splash ~ ~ ~ 0.2 0 0.2 0 4 force @a[distance=..32]
particle minecraft:falling_water ~ ~1.4 ~ 0.25 0.3 0.25 0 2 force @a[distance=..32]
