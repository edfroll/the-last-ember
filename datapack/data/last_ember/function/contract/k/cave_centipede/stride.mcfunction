# generated (tools/build/hunt_dp.py): a step of the chase (every tick: its body follows its path point by point)
execute unless entity @a[tag=le.hhd,distance=..1.9] unless entity @e[type=minecraft:marker,tag=le.hcp,distance=..1.8] facing entity @e[type=minecraft:marker,tag=le.hcp,limit=1] feet positioned ^ ^ ^0.17 run function last_ember:contract/k/cave_centipede/go
