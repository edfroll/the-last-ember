# generated: as the monster of r1_wolf, every second of the ritual
effect give @s minecraft:slowness 2 1 true
execute in minecraft:overworld run particle minecraft:soul_fire_flame 96 79.2 -490 3 0.05 3 0 24 force
execute unless score #incircle_r1_wolf le.ct matches 1 run return run title @a[tag=le.cp_r1_wolf] actionbar {"text": "Не выходи из круга", "color": "gold"}
execute in minecraft:overworld positioned 96 79 -490 unless entity @s[distance=..12] run return run title @a[tag=le.cp_r1_wolf] actionbar {"text": "Не отпускай его", "color": "gold"}
scoreboard players remove #r1_wolf_rt le.ct 1
scoreboard players operation #show le.ct = #r1_wolf_rt le.ct
title @a[tag=le.cp_r1_wolf] actionbar [{"text": "Ритуал: ", "color": "gray"},{"score":{"name":"#show","objective":"le.ct"},"color":"gold"}]
particle minecraft:enchant ~ ~1.5 ~ 0.6 0.8 0.6 0.5 30
scoreboard players set #incircle_r1_wolf le.ct 0
execute if score #r1_wolf_rt le.ct matches ..0 run function last_ember:contract/gen/cure_r1_wolf
