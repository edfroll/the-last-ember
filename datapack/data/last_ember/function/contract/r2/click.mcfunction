# generated (tools/build/hunt_dp.py): advancement reward: a player right-clicked Liv
advancement revoke @s only last_ember:contract/r2_click
tag @s add le.clicker
scoreboard players set #ck le.ct 0
execute as @e[type=minecraft:interaction,tag=le.cr2i,distance=..8] if function last_ember:bonfire/is_mine run scoreboard players set #ck le.ct 1
execute as @e[type=minecraft:interaction,tag=le.cr2i,distance=..8] if function last_ember:bonfire/is_mine run data remove entity @s interaction
tag @s remove le.clicker
execute if score #ck le.ct matches 1 run function last_ember:contract/r2/liv_talk
