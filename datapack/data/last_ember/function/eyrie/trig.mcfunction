# T-044: a button of the Falconer's windows: only within 6 of him; the window goes to the one who pressed
scoreboard players operation #k le.ey = @s le.eytrig
scoreboard players set @s le.eytrig 0
scoreboard players enable @s le.eytrig
execute unless entity @e[type=minecraft:mannequin,tag=le.eyman,distance=..6] run return 0
execute if score #k le.ey matches 1..5 run scoreboard players operation @s le.eywin = #k le.ey
execute if score #k le.ey matches 1 run return run dialog show @s last_ember:eyrie/menu
execute if score #k le.ey matches 2 run return run dialog show @s last_ember:eyrie/birds
execute if score #k le.ey matches 3 run return run dialog show @s last_ember:eyrie/bridge
execute if score #k le.ey matches 4 run return run dialog show @s last_ember:eyrie/spring
execute if score #k le.ey matches 5 run return run dialog show @s last_ember:eyrie/down
