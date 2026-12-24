# generated (tools/build/hunt_dp.py): 1 = something can stand here (or swim, #wet)
execute if score #wet le.ct matches 1 if block ~ ~ ~ minecraft:water if block ~ ~1 ~ #last_ember:near_water run return 1
execute unless block ~ ~ ~ #last_ember:blink_pass run return 0
execute unless block ~ ~1 ~ #last_ember:blink_pass run return 0
execute if block ~ ~-1 ~ #last_ember:blink_pass run return 0
execute if block ~ ~-1 ~ #last_ember:near_wet run return 0
return 1
