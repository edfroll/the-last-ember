# generated (tools/build/hunt_dp.py): in the dark: to the nearest, a blow, back to the water
scoreboard players operation #x le.hun = @s le.hut
scoreboard players operation #x le.hun %= #6 le.hun
execute if score #x le.hun matches 0 run function last_ember:contract/k/lake_maiden/traces
scoreboard players operation #x le.hun = @s le.hut
scoreboard players operation #x le.hun %= #10 le.hun
execute if score #x le.hun matches 0 run function last_ember:contract/k/lake_maiden/target
execute if score @s le.hus matches 2 run return run function last_ember:contract/k/lake_maiden/retreat
execute unless entity @a[tag=le.htm] run return 0
execute if score @s le.lcd matches ..0 if entity @a[tag=le.htm,distance=..2.1] run return run function last_ember:contract/k/lake_maiden/grab
execute unless entity @a[tag=le.htm,distance=..1.6] facing entity @p[tag=le.htm] feet rotated ~ 0 run function last_ember:contract/k/lake_maiden/go13
