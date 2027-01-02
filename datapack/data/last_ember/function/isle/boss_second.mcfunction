# T-047: every second, the hall loaded: the keeper by his state (he is there once, of this generation), the lanterns, the doors
execute as @e[type=minecraft:elder_guardian,tag=le.is_boss] unless score @s le.isg = #gb le.is run function last_ember:isle/vanish
execute unless score #st le.is matches 1 as @e[type=minecraft:guardian,tag=le.is_x] run function last_ember:isle/vanish
function last_ember:isle/gen/lights
function last_ember:isle/gen/doors
execute if score #st le.is matches 2 as @e[type=minecraft:elder_guardian,tag=le.is_boss] run return run function last_ember:isle/vanish
execute if score #st le.is matches 2 run return 0
execute if score #df le.is matches 0 run return run execute if function last_ember:isle/gen/arena_in run function last_ember:isle/boss_peace
execute if entity @e[type=minecraft:elder_guardian,tag=le.is_boss] run scoreboard players set #mb le.is 0
execute unless entity @e[type=minecraft:elder_guardian,tag=le.is_boss] run scoreboard players add #mb le.is 1
execute if score #st le.is matches 0 if score #mb le.is matches 2.. run return run function last_ember:isle/gen/summon
execute if score #st le.is matches 0 run return 0
execute if score #mb le.is matches 3.. run return run function last_ember:isle/boss_sleep
execute as @e[type=minecraft:elder_guardian,tag=le.is_boss,limit=1] run function last_ember:isle/boss_lone
# the air of the third room belongs to the fight: 15 s with nobody here and there end it
execute if function last_ember:isle/gen/arena_in run return run scoreboard players set #empty le.is 0
scoreboard players add #empty le.is 1
execute if score #empty le.is matches 15.. run function last_ember:isle/boss_sleep
