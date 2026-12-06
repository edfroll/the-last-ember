# generated: as the monster of r1_wolf: the ritual starts when all is ready
execute unless score #incircle_r1_wolf le.ct matches 1 run return 0
execute unless score @s le.ls matches 2 run return 0
execute in minecraft:overworld positioned 96 79 -490 unless entity @s[distance=..12] run return run title @a[tag=le.cp_r1_wolf,distance=..32] actionbar {"text": "Приведите его к кругу", "color": "gray"}
execute unless predicate last_ember:contract/midnight run return run title @a[distance=..32] actionbar {"text": "Не время. Ритуал — в полночь", "color": "gray"}
scoreboard players set #r1_wolf_rs le.ct 1
scoreboard players set #r1_wolf_rt le.ct 40
title @a[tag=le.cp_r1_wolf] title {"text": "Ритуал", "color": "gold"}
title @a[tag=le.cp_r1_wolf] subtitle {"text": "Держите его. Не убивайте и не отпускайте.", "color": "gray"}
execute in minecraft:overworld positioned 96 79 -490 run playsound minecraft:block.beacon.activate block @a[distance=..32] ~ ~ ~ 1 0.6
scoreboard players set #incircle_r1_wolf le.ct 0
