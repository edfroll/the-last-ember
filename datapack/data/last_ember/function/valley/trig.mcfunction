# T-042: a button of the Keeper's windows: only within 6 of him; the window goes to the one who pressed
scoreboard players operation #k le.vl = @s le.ktrig
scoreboard players set @s le.ktrig 0
scoreboard players enable @s le.ktrig
execute unless entity @e[type=minecraft:mannequin,tag=le.vkeeper,distance=..6] run return 0
execute if score #k le.vl matches 1 run return run function last_ember:valley/menu
execute if score #k le.vl matches 2 if score #faded le.vl matches 1 run return run function last_ember:valley/menu
execute if score #k le.vl matches 2..6 run scoreboard players operation @s le.kwin = #k le.vl
execute if score #k le.vl matches 2..6 run scoreboard players add @s le.kwin 10
execute if score #k le.vl matches 2 run return run dialog show @s last_ember:valley/water
execute if score #k le.vl matches 3 run return run dialog show @s last_ember:valley/little
execute if score #k le.vl matches 4 run return run dialog show @s last_ember:valley/other
execute if score #k le.vl matches 5 run return run dialog show @s last_ember:valley/roads
execute if score #k le.vl matches 6 run return run dialog show @s last_ember:valley/self
