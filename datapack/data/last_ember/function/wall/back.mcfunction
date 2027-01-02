# T-056: as a passenger who left the game on the way: off the seat, the seat away, to the station the cage went to
execute on vehicle if entity @s[tag=le.wlseat] run tag @s add le.wldel
ride @s dismount
kill @e[type=minecraft:item_display,tag=le.wldel]
function last_ember:wall/gen/back
tag @s remove le.lift
