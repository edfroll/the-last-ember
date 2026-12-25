# generated (tools/build/hunt_dp.py): le.hus 5
scoreboard players operation #x le.hun = @s le.hut
scoreboard players operation #x le.hun %= #3 le.l
execute rotated as @s rotated ~ 0 if score #x le.hun matches 0 positioned ^ ^1.6 ^-0.5 run particle minecraft:electric_spark ~ ~ ~ 0.35 0.6 0.35 0.15 3
execute rotated as @s rotated ~ 0 if score #x le.hun matches 1 positioned ^ ^1.6 ^-0.5 run particle minecraft:wax_on ~ ~ ~ 0.35 0.6 0.35 1 2
execute if score @s le.hut matches 40 if entity @a[tag=le.hhd,distance=..3.4] run function last_ember:contract/k/cave_centipede/snatch
execute if score @s le.hut matches 50 run function last_ember:lab/gen/cent_rear_up
execute if score @s le.hut matches 72 run function last_ember:contract/k/cave_centipede/slam_hit
execute if score @s le.hut matches 80.. run function last_ember:contract/k/cave_centipede/down
