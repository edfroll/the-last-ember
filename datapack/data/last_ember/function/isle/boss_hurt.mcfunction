# T-047: advancement reward: a player hit the keeper: asleep - he wakes; the player takes part in this fight
advancement revoke @s only last_ember:isle/boss_hurt
execute if score #st le.is matches 2 run return 0
execute if score #st le.is matches 0 as @e[type=minecraft:elder_guardian,tag=le.is_boss,limit=1] run function last_ember:isle/boss_wake
tag @s add le.isp
scoreboard players operation @s le.isf = #fight le.is
