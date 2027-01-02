# T-056: advancement reward: a player right-clicked a crank, a winch or the shut grille
advancement revoke @s only last_ember:wall/click
tag @s add le.wlme
execute as @e[type=minecraft:interaction,tag=le.wl,distance=..8] if function last_ember:wall/is_mine run tag @s add le.wlhit
execute as @e[type=minecraft:interaction,tag=le.wlhit,distance=..8] run data remove entity @s interaction
execute as @e[type=minecraft:interaction,tag=le.wlhit,distance=..8,limit=1,sort=nearest] run function last_ember:wall/gen/click
tag @e[type=minecraft:interaction,tag=le.wlhit] remove le.wlhit
tag @s remove le.wlme
