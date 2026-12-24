# generated (tools/build/hunt_dp.py): a step of 0.13 where the caller looks, or round what is in the way
rotate @s ~ 0
execute rotated ~ 0 if function last_ember:contract/k/lake_maiden/try13 run return 1
execute if entity @s[y_rotation=-180..0] rotated ~-40 0 if function last_ember:contract/k/lake_maiden/try13 run return 1
execute if entity @s[y_rotation=-180..0] rotated ~-80 0 if function last_ember:contract/k/lake_maiden/try13 run return 1
execute if entity @s[y_rotation=-180..0] rotated ~-105 0 if function last_ember:contract/k/lake_maiden/try13 run return 1
execute if entity @s[y_rotation=-180..0] rotated ~40 0 if function last_ember:contract/k/lake_maiden/try13 run return 1
execute if entity @s[y_rotation=-180..0] rotated ~80 0 if function last_ember:contract/k/lake_maiden/try13 run return 1
execute if entity @s[y_rotation=0..180] rotated ~40 0 if function last_ember:contract/k/lake_maiden/try13 run return 1
execute if entity @s[y_rotation=0..180] rotated ~80 0 if function last_ember:contract/k/lake_maiden/try13 run return 1
execute if entity @s[y_rotation=0..180] rotated ~105 0 if function last_ember:contract/k/lake_maiden/try13 run return 1
execute if entity @s[y_rotation=0..180] rotated ~-40 0 if function last_ember:contract/k/lake_maiden/try13 run return 1
execute if entity @s[y_rotation=0..180] rotated ~-80 0 if function last_ember:contract/k/lake_maiden/try13 run return 1
return 0
