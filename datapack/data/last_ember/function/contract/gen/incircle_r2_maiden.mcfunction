# generated: a player stands in the ritual circle of r2_maiden
execute unless items entity @s weapon.* *[minecraft:custom_data~{le_citem:"r2_ribbon"}] run return run title @s actionbar {"text": "Нужна вещь из её прошлой жизни", "color": "gray"}
scoreboard players set #incircle_r2_maiden le.ct 1
