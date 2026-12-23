# T-047: as/at a player whom the mist does not let in: a white veil; once the water before the pier is loaded (some ticks) - there with the boat
# and everybody in it (`tp` of the boat alone keeps its passengers), a swimmer onto the pier
execute on vehicle on passengers if entity @s[type=minecraft:player] run function last_ember:isle/fog_veil
execute unless predicate last_ember:isle/rides run function last_ember:isle/fog_veil
function last_ember:isle/gen/force
execute unless function last_ember:isle/gen/land run return 0
scoreboard players add #backs le.is 1
execute unless predicate last_ember:isle/rides run return run function last_ember:isle/gen/land_swim
execute on vehicle run function last_ember:isle/gen/land_boat
