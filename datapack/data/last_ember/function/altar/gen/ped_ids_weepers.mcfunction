# generated: a box of weepers without its number (or with another one) gets it
execute as @e[type=minecraft:interaction,tag=le.ped1] unless score @s le.pid matches 1 run scoreboard players set @s le.pid 1
execute as @e[type=minecraft:interaction,tag=le.ped2] unless score @s le.pid matches 2 run scoreboard players set @s le.pid 2
execute as @e[type=minecraft:interaction,tag=le.ped3] unless score @s le.pid matches 3 run scoreboard players set @s le.pid 3
execute as @e[type=minecraft:interaction,tag=le.ped4] unless score @s le.pid matches 4 run scoreboard players set @s le.pid 4
