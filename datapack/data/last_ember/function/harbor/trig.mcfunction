# T-045: a button of the Fisher's windows: only within 6 of him; the window goes to the one who pressed
scoreboard players operation #k le.hb = @s le.hbtrig
scoreboard players set @s le.hbtrig 0
scoreboard players enable @s le.hbtrig
execute unless entity @e[type=minecraft:mannequin,tag=le.hbman,distance=..6] run return 0
execute if score #k le.hb matches 1..6 run scoreboard players operation @s le.hbwin = #k le.hb
execute if score #k le.hb matches 1 run return run dialog show @s last_ember:harbor/menu
execute if score #k le.hb matches 2 run return run dialog show @s last_ember:harbor/port
execute if score #k le.hb matches 3 run return run dialog show @s last_ember:harbor/store
execute if score #k le.hb matches 4 run return run dialog show @s last_ember:harbor/breath
execute if score #k le.hb matches 5 run return run dialog show @s last_ember:harbor/light
execute if score #k le.hb matches 6 run dialog show @s last_ember:harbor/colossus
