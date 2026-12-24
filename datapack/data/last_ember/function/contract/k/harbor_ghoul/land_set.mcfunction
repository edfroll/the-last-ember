# generated (tools/build/hunt_dp.py): the end of the leap is here
scoreboard players set #g_land le.hun 1
summon minecraft:marker ~ ~ ~ {Tags:["le.hlm"]}
execute store result score #g_ex le.hun run data get entity @e[type=minecraft:marker,tag=le.hlm,limit=1] Pos[0] 100
execute store result score #g_ey le.hun run data get entity @e[type=minecraft:marker,tag=le.hlm,limit=1] Pos[1] 100
execute store result score #g_ez le.hun run data get entity @e[type=minecraft:marker,tag=le.hlm,limit=1] Pos[2] 100
kill @e[type=minecraft:marker,tag=le.hlm]
return 1
