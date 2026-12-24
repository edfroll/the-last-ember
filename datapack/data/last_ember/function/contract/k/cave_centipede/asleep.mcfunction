# generated (tools/build/hunt_dp.py): le.ls 0: under the ground until somebody is heard in its hall
execute unless score @s le.hus matches 0 run function last_ember:contract/k/cave_centipede/bed
scoreboard players operation #x le.hun = #gt le.l
scoreboard players operation #x le.hun %= #2 le.l
execute if score #x le.hun matches 1 run return 1
execute unless entity @a[gamemode=!spectator,gamemode=!creative,distance=..24] run return 1
scoreboard players remove #c_rum le.hun 2
execute if score #c_rum le.hun matches ..0 if entity @a[gamemode=!spectator,gamemode=!creative,distance=..16] run function last_ember:contract/k/cave_centipede/sleep_rumble
execute as @a[gamemode=!spectator,gamemode=!creative,distance=..32] run function last_ember:contract/k/cave_centipede/ear
execute if entity @a[tag=le.hhd] run function last_ember:contract/k/cave_centipede/start
tag @a[tag=le.hhd] remove le.hhd
return 1
