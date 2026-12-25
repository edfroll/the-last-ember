# generated (tools/build/hunt_dp.py): everybody is quiet: round and round under the hall
scoreboard players set @s le.hus 1
execute unless entity @e[type=minecraft:marker,tag=le.hcp,distance=..0.5] run return 0
scoreboard players add #c_ci le.hun 1
execute if score #c_ci le.hun matches 6.. run scoreboard players set #c_ci le.hun 0
execute if score #c_ci le.hun matches 0 run tp @e[type=minecraft:marker,tag=le.hcp,limit=1] -848.8 60.5 -235
execute if score #c_ci le.hun matches 1 run tp @e[type=minecraft:marker,tag=le.hcp,limit=1] -850.9 60.5 -231.36
execute if score #c_ci le.hun matches 2 run tp @e[type=minecraft:marker,tag=le.hcp,limit=1] -855.1 60.5 -231.36
execute if score #c_ci le.hun matches 3 run tp @e[type=minecraft:marker,tag=le.hcp,limit=1] -857.2 60.5 -235
execute if score #c_ci le.hun matches 4 run tp @e[type=minecraft:marker,tag=le.hcp,limit=1] -855.1 60.5 -238.64
execute if score #c_ci le.hun matches 5 run tp @e[type=minecraft:marker,tag=le.hcp,limit=1] -850.9 60.5 -238.64
