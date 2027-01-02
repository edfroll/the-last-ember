# T-057: as a player at his place: is he by the warmth? 1 = yes: the Warmth of the Ember (le.warm, T-013), a burning bonfire within 8, a lit campfire within 4
# (looked for every 2 seconds, and only while there is cold to take away)
execute if entity @s[tag=le.warm] run return 1
execute if function last_ember:cold/gen/bonfires run return 1
execute if score @s le.cold matches 0 if score @s le.cfw matches 0 run return fail
scoreboard players remove @s le.cfs 1
execute if score @s le.cfs matches 1.. if score @s le.cfw matches 1 run return 1
execute if score @s le.cfs matches 1.. run return fail
scoreboard players set @s le.cfs 2
scoreboard players set @s le.cfw 0
execute if predicate last_ember:cold/campfire run scoreboard players set @s le.cfw 1
execute if score @s le.cfw matches 1 run return 1
return fail
