# generated (tools/build/hunt_dp.py): by day, every second: into the lake; 1 = under water
scoreboard players add #m_dawn le.hun 1
scoreboard players set @s le.hus 2
scoreboard players set @s le.hut 0
scoreboard players set #m_ret le.hun 2000
scoreboard players set #m_vial le.hun 0
execute if score @s le.ls matches 1 run return 1
execute if score #m_dawn le.hun matches 8.. run return 1
execute store result score #y le.hun run data get entity @s Pos[1] 100
execute if score #y le.hun matches ..5050 run return 1
return 0
