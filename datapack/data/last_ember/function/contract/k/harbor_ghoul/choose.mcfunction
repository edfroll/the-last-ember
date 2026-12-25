# generated (tools/build/hunt_dp.py): every 10 ticks: the nearest player and the water point he can be leapt at from; none: down it goes
tag @a remove le.htg
tag @p[gamemode=!spectator,gamemode=!creative,distance=..40] add le.htg
scoreboard players set #g_st le.hun 0
function last_ember:contract/k/harbor_ghoul/pos
execute if score #g_hid le.hun matches 1.. run scoreboard players remove #g_hid le.hun 10
execute if score #g_hid le.hun matches 1.. run return run function last_ember:contract/k/harbor_ghoul/hide
execute if score #g_z le.hun matches ..15900 as @a[tag=le.htg] at @s run function last_ember:contract/k/harbor_ghoul/stations_n
execute if score #g_st le.hun matches 0 as @a[tag=le.htg] at @s run function last_ember:contract/k/harbor_ghoul/stations_s
execute if score #g_st le.hun matches 0 as @a[tag=le.htg] at @s run function last_ember:contract/k/harbor_ghoul/stations_n
execute as @a[tag=le.htg] at @s if block ~ ~ ~ minecraft:water if function last_ember:contract/k/harbor_ghoul/in_bay run function last_ember:contract/k/harbor_ghoul/chase
execute if score #g_st le.hun matches 0 run return run function last_ember:contract/k/harbor_ghoul/hide
scoreboard players set #g_hide le.hun 0
execute unless score #g_st le.hun matches 2 run scoreboard players set #g_dy le.hun 6090
# the other row while it is beside the house on piles: not through the house - down and up there
execute if score #g_x le.hun matches -126280.. run function last_ember:contract/k/harbor_ghoul/row
