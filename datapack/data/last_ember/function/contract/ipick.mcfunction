# T-037: advancement reward: a player right-clicked a quest item lying at its home (the ring in the burrow, the remains in the reeds)
advancement revoke @s only last_ember:contract/ipick
tag @s add le.clicker
scoreboard players set #ck le.ct 0
function last_ember:contract/gen/ipick
execute as @e[type=minecraft:interaction,tag=le.cipick,distance=..8] if function last_ember:bonfire/is_mine run data remove entity @s interaction
tag @s remove le.clicker
