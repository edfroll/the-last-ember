# generated (tools/build/hunt_dp.py): who is heard now (tag le.hhd); the point it goes to = the nearest of them
tag @a[tag=le.hhd] remove le.hhd
execute as @a[gamemode=!spectator,gamemode=!creative,distance=..32] run function last_ember:contract/k/cave_centipede/ear
execute store result score #c_n le.hun if entity @a[tag=le.hhd]
execute if score #c_n le.hun matches 0 run return run scoreboard players add #c_sil le.hun 1
scoreboard players set #c_sil le.hun 0
scoreboard players set #c_has le.hun 1
execute as @a[tag=le.hhd,sort=nearest,limit=1] at @s run tp @e[type=minecraft:marker,tag=le.hcp,limit=1] ~ ~ ~
function last_ember:contract/k/cave_centipede/clamp
