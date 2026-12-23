# T-044: as/at the pushed player, 5 ticks: teleports (the motion of a player can not be set); the rest is the ordinary fall. Only he moves
scoreboard players remove @s le.eyp 1
execute if block ~0.8 ~0.1 ~ #last_ember:blink_pass if block ~0.8 ~1.1 ~ #last_ember:blink_pass run tp @s ~0.42 ~ ~
