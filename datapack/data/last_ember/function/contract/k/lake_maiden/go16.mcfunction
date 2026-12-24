# generated (tools/build/hunt_dp.py): two ticks of her way (0.32) where the caller looks, or round what is in the way; no way at all: she looks again half a second later
execute if score #m_stuck le.hun > #gt le.l run return 0
rotate @s ~ 0
execute rotated ~ 0 if function last_ember:contract/k/lake_maiden/try16 run return 1
execute if entity @s[y_rotation=-180..0] rotated ~-40 0 if function last_ember:contract/k/lake_maiden/try16 run return 1
execute if entity @s[y_rotation=-180..0] rotated ~-80 0 if function last_ember:contract/k/lake_maiden/try16 run return 1
execute if entity @s[y_rotation=-180..0] rotated ~-105 0 if function last_ember:contract/k/lake_maiden/try16 run return 1
execute if entity @s[y_rotation=-180..0] rotated ~40 0 if function last_ember:contract/k/lake_maiden/try16 run return 1
execute if entity @s[y_rotation=-180..0] rotated ~80 0 if function last_ember:contract/k/lake_maiden/try16 run return 1
execute if entity @s[y_rotation=0..180] rotated ~40 0 if function last_ember:contract/k/lake_maiden/try16 run return 1
execute if entity @s[y_rotation=0..180] rotated ~80 0 if function last_ember:contract/k/lake_maiden/try16 run return 1
execute if entity @s[y_rotation=0..180] rotated ~105 0 if function last_ember:contract/k/lake_maiden/try16 run return 1
execute if entity @s[y_rotation=0..180] rotated ~-40 0 if function last_ember:contract/k/lake_maiden/try16 run return 1
execute if entity @s[y_rotation=0..180] rotated ~-80 0 if function last_ember:contract/k/lake_maiden/try16 run return 1
scoreboard players operation #m_stuck le.hun = #gt le.l
scoreboard players add #m_stuck le.hun 10
return 0
