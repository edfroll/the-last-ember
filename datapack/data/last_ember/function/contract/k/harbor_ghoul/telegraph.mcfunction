# generated (tools/build/hunt_dp.py): le.hus 2: the water boils where it will leap from
execute positioned ~ 63 ~ run particle minecraft:bubble_column_up ~ ~-0.3 ~ 0.7 0.3 0.7 0.1 10 force @a[distance=..48]
execute positioned ~ 63 ~ run particle minecraft:splash ~ ~0.1 ~ 0.9 0.1 0.9 0.1 14 force @a[distance=..48]
execute if entity @a[tag=le.htg] facing entity @p[tag=le.htg] feet run rotate @s ~ 0
execute if score @s le.hut matches 20.. run function last_ember:contract/k/harbor_ghoul/leap
