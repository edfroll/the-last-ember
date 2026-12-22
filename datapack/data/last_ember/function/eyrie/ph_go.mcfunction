# T-044: every tick for 2 s: the leaving phantoms, east and up, then out of the world without a trace
scoreboard players add #go le.ey 1
execute if score #go le.ey matches 40.. as @e[type=minecraft:phantom,tag=le.eygo] at @s run tp @s ~ -1000 ~
execute if score #go le.ey matches 40.. run return run kill @e[type=minecraft:phantom,tag=le.eygo]
execute as @e[type=minecraft:phantom,tag=le.eygo] at @s run tp @s ~0.7 ~0.12 ~ -90 -10
schedule function last_ember:eyrie/ph_go 1t replace
