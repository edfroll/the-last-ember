# T-043: advancement reward: a player right-clicked a click box of the place: which one he clicked is known by its `target`
advancement revoke @s only last_ember:black_water/click
tag @s add le.bwme
execute as @e[type=minecraft:interaction,tag=le.bwclick,distance=..8] if function last_ember:black_water/is_me run function last_ember:black_water/gen/clicked
tag @s remove le.bwme
