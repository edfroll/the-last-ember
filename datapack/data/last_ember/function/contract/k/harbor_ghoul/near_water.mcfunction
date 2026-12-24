# generated (tools/build/hunt_dp.py): 1 = open water within 3 (not the water under a floor)
execute positioned ~3 62 ~ if block ~ ~ ~ minecraft:water if block ~ ~1 ~ #last_ember:blink_pass run return 1
execute positioned ~-3 62 ~ if block ~ ~ ~ minecraft:water if block ~ ~1 ~ #last_ember:blink_pass run return 1
execute positioned ~ 62 ~3 if block ~ ~ ~ minecraft:water if block ~ ~1 ~ #last_ember:blink_pass run return 1
execute positioned ~ 62 ~-3 if block ~ ~ ~ minecraft:water if block ~ ~1 ~ #last_ember:blink_pass run return 1
execute positioned ~2 62 ~2 if block ~ ~ ~ minecraft:water if block ~ ~1 ~ #last_ember:blink_pass run return 1
execute positioned ~-2 62 ~2 if block ~ ~ ~ minecraft:water if block ~ ~1 ~ #last_ember:blink_pass run return 1
execute positioned ~2 62 ~-2 if block ~ ~ ~ minecraft:water if block ~ ~1 ~ #last_ember:blink_pass run return 1
execute positioned ~-2 62 ~-2 if block ~ ~ ~ minecraft:water if block ~ ~1 ~ #last_ember:blink_pass run return 1
execute positioned ~2 62 ~ if block ~ ~ ~ minecraft:water if block ~ ~1 ~ #last_ember:blink_pass run return 1
execute positioned ~-2 62 ~ if block ~ ~ ~ minecraft:water if block ~ ~1 ~ #last_ember:blink_pass run return 1
execute positioned ~ 62 ~2 if block ~ ~ ~ minecraft:water if block ~ ~1 ~ #last_ember:blink_pass run return 1
execute positioned ~ 62 ~-2 if block ~ ~ ~ minecraft:water if block ~ ~1 ~ #last_ember:blink_pass run return 1
execute positioned ~1 62 ~ if block ~ ~ ~ minecraft:water if block ~ ~1 ~ #last_ember:blink_pass run return 1
execute positioned ~-1 62 ~ if block ~ ~ ~ minecraft:water if block ~ ~1 ~ #last_ember:blink_pass run return 1
execute positioned ~ 62 ~1 if block ~ ~ ~ minecraft:water if block ~ ~1 ~ #last_ember:blink_pass run return 1
execute positioned ~ 62 ~-1 if block ~ ~ ~ minecraft:water if block ~ ~1 ~ #last_ember:blink_pass run return 1
execute positioned ~ 62 ~ if block ~ ~ ~ minecraft:water if block ~ ~1 ~ #last_ember:blink_pass run return 1
return 0
