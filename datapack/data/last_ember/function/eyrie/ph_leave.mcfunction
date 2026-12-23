# T-044: the phantoms fly away through the mouth and are gone
tag @e[type=minecraft:phantom,tag=le.eyph] add le.eygo
execute as @e[type=minecraft:phantom,tag=le.eygo] run data merge entity @s {NoAI:1b,Invulnerable:1b}
scoreboard players set #phn le.ey 0
scoreboard players set #go le.ey 0
schedule function last_ember:eyrie/ph_go 1t replace
