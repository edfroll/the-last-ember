# T-049: a player clicked the scrap of the sea chart on the leader's table: one per player (tag le.ebmap); the sheet stays on the table
advancement revoke @s only last_ember:ebb/map
execute if entity @s[tag=le.ebmap] run return 0
tag @s add le.ebmap
scoreboard players add #maps le.eb 1
execute at @s run function last_ember:give/loot {table:"last_ember:ebb/chart",need:1}
execute at @s run playsound minecraft:item.book.page_turn player @s ~ ~ ~ 1 1
