# generated (tools/build/hunt_dp.py): le.hus 8
tp @s ~ ~-0.125 ~
execute at @s run function last_ember:contract/k/cave_centipede/body
particle minecraft:block{block_state:"minecraft:coarse_dirt"} ~ ~0.3 ~ 0.6 0.1 0.6 0.05 6
execute if score @s le.hut matches 12.. run function last_ember:contract/k/cave_centipede/burrowed
