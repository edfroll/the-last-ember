# generated (tools/build/hunt_dp.py): 1 = ground under it, room for its height, not beyond its leash
execute if entity @e[type=minecraft:drowned,tag=le.hghoul,distance=10.5..] unless entity @e[type=minecraft:drowned,tag=le.hghoul,distance=..10.5] run return 0
execute positioned -1272 61 158 unless entity @s[distance=..29] run return 0
execute if block ~ ~-0.6 ~ #last_ember:blink_pass run return 0
execute if block ~ ~-0.6 ~ #last_ember:near_wet run return 0
execute unless block ~ ~0.1 ~ #last_ember:blink_pass run return 0
execute unless block ~ ~1.1 ~ #last_ember:blink_pass run return 0
execute unless block ~ ~2.1 ~ #last_ember:blink_pass run return 0
return 1
