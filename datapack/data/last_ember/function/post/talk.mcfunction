# T-056: advancement reward: a player right-clicked one of the people or the map
advancement revoke @s only last_ember:post/talk
tag @s add le.pme
execute as @e[type=minecraft:interaction,tag=le.ptalk,distance=..8] if function last_ember:post/is_mine run tag @s add le.phit
execute as @e[type=minecraft:interaction,tag=le.phit,distance=..8] run data remove entity @s interaction
execute as @e[type=minecraft:interaction,tag=le.phit,distance=..8,sort=nearest,limit=1] run function last_ember:post/gen/say
tag @e[type=minecraft:interaction,tag=le.phit] remove le.phit
tag @s remove le.pme
