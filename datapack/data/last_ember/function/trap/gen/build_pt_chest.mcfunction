# generated: build pt_chest
scoreboard players set #pt_chest_bl le.tr 1
execute in minecraft:overworld unless entity @e[type=minecraft:marker,tag=le.cc,scores={le.tid=17}] run summon minecraft:marker 83.5 215.5 363.5 {Tags:["le.cc"]}
execute in minecraft:overworld positioned 83 215 363 as @e[type=minecraft:marker,tag=le.cc,distance=..2,limit=1] unless score @s le.tid matches 1.. run scoreboard players set @s le.tid 17
