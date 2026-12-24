# generated (tools/build/hunt_dp.py): seen: slower; in light - to the light
scoreboard players operation #x le.hun = @s le.hut
scoreboard players operation #x le.hun %= #10 le.hun
execute if score #x le.hun matches 0 run function last_ember:contract/k/lake_maiden/target
execute if score #x le.hun matches 4 run particle minecraft:falling_water ~ ~1.2 ~ 0.3 0.6 0.3 0 3
execute if score #m_dawn le.hun matches 1.. run return run function last_ember:contract/k/lake_maiden/retreat
execute if score @s le.hus matches 2 run scoreboard players set @s le.hus 1
execute if score #m_lit le.hun matches 1 run return run function last_ember:contract/k/lake_maiden/to_light
execute unless entity @a[tag=le.htm] run return 0
execute if score #m_vial le.hun > #gt le.l if score @s le.lcd matches ..0 if entity @a[tag=le.htm,distance=..2.1] run return run function last_ember:contract/k/lake_maiden/grab
execute unless entity @a[tag=le.htm,distance=..1.6] facing entity @p[tag=le.htm] feet rotated ~ 0 run function last_ember:contract/k/lake_maiden/go8
