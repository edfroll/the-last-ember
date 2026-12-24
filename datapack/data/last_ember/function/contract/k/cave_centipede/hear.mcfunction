# generated (tools/build/hunt_dp.py): who is heard now (tag le.hhd)
tag @a[tag=le.hhd] remove le.hhd
execute as @a[gamemode=!spectator,gamemode=!creative,distance=..32] run function last_ember:contract/k/cave_centipede/ear
execute store result score #c_n le.hun if entity @a[tag=le.hhd]
execute if score #c_n le.hun matches 0 run return run scoreboard players add #c_sil le.hun 2
scoreboard players set #c_sil le.hun 0
execute unless score #t10 le.ct matches 1..5 unless score #t10 le.ct matches 8 run function last_ember:contract/k/cave_centipede/mark
