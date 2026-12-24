# T-047: peaceful difficulty, somebody in the hall: the keeper counts as defeated (as the King of T-029), no trophies
scoreboard players set #st le.is 2
scoreboard players set #die le.is -1
scoreboard players set #dark le.is 0
scoreboard players set #won le.is -1
execute store result storage last_ember:isle boss int 1 run scoreboard players get #st le.is
execute as @e[type=minecraft:elder_guardian,tag=le.is_boss] run function last_ember:isle/vanish
function last_ember:isle/gen/lights
function last_ember:isle/gen/doors
