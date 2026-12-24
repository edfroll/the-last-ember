# generated (tools/build/hunt_dp.py): by day, every second: into the water and down; 1 = out of sight
scoreboard players add #g_dawn le.hun 1
execute if score @s le.hus matches 4 run function last_ember:contract/k/harbor_ghoul/dive
execute if score @s le.hus matches 1..2 run function last_ember:contract/k/harbor_ghoul/travel
execute if score @s le.hus matches 6 if score @s le.hut matches 20.. run scoreboard players set #g_dawn le.hun 9
execute if score @s le.ls matches 1 run scoreboard players set #g_dawn le.hun 9
execute if score #g_dawn le.hun matches ..8 run return 0
execute as @e[type=minecraft:drowned,tag=le.hbrw] run function last_ember:contract/m/vanish
return 1
