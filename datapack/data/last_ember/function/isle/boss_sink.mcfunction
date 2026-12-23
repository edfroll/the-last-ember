# T-047: as/at the keeper dying: down, a slow turn, bubbles; at the end the vanilla death without its drops and its experience
execute if block ~ ~-0.2 ~ minecraft:water run tp @s ~ ~-0.09 ~ ~3 ~
particle minecraft:bubble ~ ~1 ~ 0.9 0.9 0.9 0.1 8 force @a[distance=..48]
execute unless score #die le.is matches 40.. run return 0
data remove entity @s last_hurt_by_player
data modify entity @s last_hurt_by_player_memory_time set value 0
data merge entity @s {Invulnerable:0b}
kill @s
