# generated: a player stands in the ritual circle of r1_wolf
execute unless items entity @s weapon.* *[minecraft:custom_data~{le_citem:"r1_ring"}] run return run title @s actionbar {"text": "Нужна вещь из его прошлой жизни", "color": "gray"}
scoreboard players set #incircle_r1_wolf le.ct 1
