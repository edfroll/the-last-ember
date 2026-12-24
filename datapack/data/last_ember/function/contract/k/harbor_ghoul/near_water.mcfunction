# generated (tools/build/hunt_dp.py): 1 = water within 3
execute positioned ~3 62 ~ if block ~ ~ ~ minecraft:water run return 1
execute positioned ~-3 62 ~ if block ~ ~ ~ minecraft:water run return 1
execute positioned ~ 62 ~3 if block ~ ~ ~ minecraft:water run return 1
execute positioned ~ 62 ~-3 if block ~ ~ ~ minecraft:water run return 1
execute positioned ~2 62 ~2 if block ~ ~ ~ minecraft:water run return 1
execute positioned ~-2 62 ~2 if block ~ ~ ~ minecraft:water run return 1
execute positioned ~2 62 ~-2 if block ~ ~ ~ minecraft:water run return 1
execute positioned ~-2 62 ~-2 if block ~ ~ ~ minecraft:water run return 1
execute positioned ~1 62 ~ if block ~ ~ ~ minecraft:water run return 1
execute positioned ~-1 62 ~ if block ~ ~ ~ minecraft:water run return 1
execute positioned ~ 62 ~1 if block ~ ~ ~ minecraft:water run return 1
execute positioned ~ 62 ~-1 if block ~ ~ ~ minecraft:water run return 1
execute positioned ~ 62 ~ if block ~ ~ ~ minecraft:water run return 1
return 0
