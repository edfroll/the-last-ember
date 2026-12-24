# T-047: every 5 ticks, somebody at the temple: the keeper turns slowly over the throne; a living player for a second in the hall: he wakes
execute as @e[type=minecraft:elder_guardian,tag=le.is_boss] at @s run rotate @s ~2 ~
execute unless function last_ember:isle/gen/hall_in run return run scoreboard players set #wk le.is 0
execute if score #df le.is matches 0 run return 0
scoreboard players add #wk le.is 1
execute if score #wk le.is matches 4.. as @e[type=minecraft:elder_guardian,tag=le.is_boss,limit=1] run function last_ember:isle/boss_wake
