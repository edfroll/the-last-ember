# generated (tools/build/hunt_dp.py): after the nearest one it hears: the claws (venom), the body
scoreboard players remove #c_slam le.hun 1
rotate @s facing entity @p[tag=le.hhd] feet
execute rotated as @s run rotate @s ~ 0
execute if score #c_slam le.hun matches ..0 if entity @a[tag=le.hhd,distance=2.5..5] run return run function last_ember:contract/k/cave_centipede/slam_start
execute if score @s le.lcd matches 20 if entity @a[tag=le.hhd,distance=..3.2] run function last_ember:contract/k/cave_centipede/bite
execute if score @s le.lcd matches ..0 if entity @a[tag=le.hhd,distance=..2.8] run function last_ember:lab/fish/swing
execute unless entity @a[tag=le.hhd,distance=..1.9] unless entity @e[type=minecraft:marker,tag=le.hcp,distance=..1.8] facing entity @e[type=minecraft:marker,tag=le.hcp,limit=1] feet positioned ^ ^ ^0.17 run tp @s ~ 62 ~
