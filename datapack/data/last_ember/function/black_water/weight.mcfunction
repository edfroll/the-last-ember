# T-043: as/at a player with the weight of the black water, once a second everywhere (bonfire/spawn_loop): a burning bonfire within 6 frees him
execute unless entity @e[type=minecraft:player,distance=..0.1] run return 0
scoreboard players set #lit le.e 0
execute as @e[type=minecraft:interaction,tag=le.hearth,distance=..6] run function last_ember:knight/hearth_lit
execute if score #lit le.e matches 1 run return run function last_ember:black_water/freed
effect give @s minecraft:slowness 3 1 true
effect give @s minecraft:weakness 3 0 true
