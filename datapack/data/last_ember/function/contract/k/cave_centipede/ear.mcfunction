# generated (tools/build/hunt_dp.py): as a player: did he walk, sprint, jump or fall (the statistics; crouching has its own) - heard for 10 ticks from now
execute if score @s le.huh matches 1.. run scoreboard players remove @s le.huh 2
scoreboard players set #x le.hun 0
execute if score @s le.hua matches 1.. run scoreboard players set #x le.hun 1
execute if score @s le.hub matches 1.. run scoreboard players set #x le.hun 1
execute if score @s le.huc matches 1.. run scoreboard players set #x le.hun 1
execute if score @s le.hud matches 1.. run scoreboard players set #x le.hun 1
execute if score #x le.hun matches 1 run function last_ember:contract/k/cave_centipede/noise
execute if score @s le.huh matches 1.. if entity @s[x=-864,y=60,z=-246,dx=21,dy=7,dz=21] run tag @s add le.hhd
