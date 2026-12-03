# T-036: a player clicked the scrap of the map on the leader's table: one per player (tag le.bmap); the sheet stays on the table
advancement revoke @s only last_ember:bands/map
execute if entity @s[tag=le.bmap] run return 0
tag @s add le.bmap
scoreboard players add #maps le.bd 1
execute at @s run function last_ember:give/loot {table:"last_ember:bands/mill_map",need:1}
execute at @s run playsound minecraft:item.book.page_turn player @s ~ ~ ~ 1 1
