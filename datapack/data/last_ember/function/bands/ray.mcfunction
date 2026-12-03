# T-036: a step (0.5) of the sentry's line of sight to @s (a player): 1 = reached his eyes, 0 = a block in the way (40 steps at most)
scoreboard players add #rs le.bd 1
execute if score #rs le.bd matches 40.. run return 0
execute positioned ~ ~-1.62 ~ if entity @s[distance=..0.8] run return 1
execute unless block ~ ~ ~ #last_ember:gaze_pass run return 0
execute positioned ^ ^ ^0.5 run return run function last_ember:bands/ray
