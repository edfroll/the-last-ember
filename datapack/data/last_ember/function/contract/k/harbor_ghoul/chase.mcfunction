# generated (tools/build/hunt_dp.py): as its prey who swims in its water: after him
scoreboard players set #g_st le.hun 2
execute store result score #g_dx le.hun run data get entity @s Pos[0] 100
execute store result score #g_dz le.hun run data get entity @s Pos[2] 100
execute store result score #g_dy le.hun run data get entity @s Pos[1] 100
scoreboard players remove #g_dy le.hun 60
execute if score #g_dy le.hun matches 6090.. run scoreboard players set #g_dy le.hun 6090
execute if score #g_dy le.hun matches ..5760 run scoreboard players set #g_dy le.hun 5760
