# generated: as the monster of r2_maiden, every second of the ritual
effect give @s minecraft:slowness 2 1 true
execute in minecraft:overworld run particle minecraft:soul_fire_flame -937 53.2 -194 3 0.05 3 0 24 force
execute unless score #incircle_r2_maiden le.ct matches 1 run return run title @a[tag=le.cp_r2_maiden] actionbar {"text": "Не выходи из круга", "color": "gold"}
scoreboard players set #incircle_r2_maiden le.ct 0
execute in minecraft:overworld positioned -937 53 -194 unless entity @s[distance=..12] run return run title @a[tag=le.cp_r2_maiden] actionbar {"text": "Не отпускай её", "color": "gold"}
execute unless score #lit_r2_maiden le.ct matches 1 run return run title @a[tag=le.cp_r2_maiden,distance=..32] actionbar {"text": "Ей темно. Посвети.", "color": "gold"}
scoreboard players remove #r2_maiden_rt le.ct 1
scoreboard players operation #show le.ct = #r2_maiden_rt le.ct
title @a[tag=le.cp_r2_maiden] actionbar [{"text": "Ритуал: ", "color": "gray"},{"score":{"name":"#show","objective":"le.ct"},"color":"gold"}]
particle minecraft:enchant ~ ~1.5 ~ 0.6 0.8 0.6 0.5 30
scoreboard players set #incircle_r2_maiden le.ct 0
execute if score #r2_maiden_rt le.ct matches ..0 run function last_ember:contract/gen/cure_r2_maiden
