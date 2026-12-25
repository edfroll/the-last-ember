# generated: as the monster of r2_maiden: the ritual starts when all is ready
execute unless score #incircle_r2_maiden le.ct matches 1 run return 0
scoreboard players set #incircle_r2_maiden le.ct 0
execute unless score @s le.ls matches 2 run return 0
execute in minecraft:overworld positioned -937 53 -194 unless entity @s[distance=..12] run return run title @a[tag=le.cp_r2_maiden,distance=..32] actionbar {"text": "Приведите её к кругу", "color": "gray"}
execute unless predicate last_ember:contract/midnight run return run title @a[distance=..32] actionbar {"text": "Не время. Ритуал — в полночь", "color": "gray"}
execute unless score #lit_r2_maiden le.ct matches 1 run return run title @a[tag=le.cp_r2_maiden,distance=..32] actionbar {"text": "Ей темно. Посвети.", "color": "gold"}
execute unless function last_ember:contract/gen/holy_r2_maiden run return run title @a[tag=le.cp_r2_maiden,distance=..32] actionbar {"text": "Чёрная вода боится святой. Нужна склянка.", "color": "aqua"}
scoreboard players set #r2_maiden_rs le.ct 1
scoreboard players set #r2_maiden_rt le.ct 40
title @a[tag=le.cp_r2_maiden] title {"text": "Ритуал", "color": "gold"}
title @a[tag=le.cp_r2_maiden] subtitle {"text": "Держите её. Не убивайте и не отпускайте.", "color": "gray"}
execute in minecraft:overworld positioned -937 53 -194 run playsound minecraft:block.beacon.activate block @a[distance=..32] ~ ~ ~ 1 0.6
scoreboard players set #incircle_r2_maiden le.ct 0
