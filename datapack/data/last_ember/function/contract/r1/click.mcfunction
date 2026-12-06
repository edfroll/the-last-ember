# T-037: advancement reward: a player right-clicked an interaction of the R1 contracts (Ivar, the father's hiding place)
advancement revoke @s only last_ember:contract/r1_click
tag @s add le.clicker
scoreboard players set #ck le.ct 0
execute as @e[type=minecraft:interaction,tag=le.civtalk,distance=..8] if function last_ember:bonfire/is_mine run scoreboard players set #ck le.ct 1
execute as @e[type=minecraft:interaction,tag=le.civcache,distance=..8] if function last_ember:bonfire/is_mine run scoreboard players set #ck le.ct 2
execute as @e[type=minecraft:interaction,tag=le.cr1i,distance=..8] if function last_ember:bonfire/is_mine run data remove entity @s interaction
tag @s remove le.clicker
function last_ember:contract/r1/gen/clicked
