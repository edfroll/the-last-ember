# generated: the clue m 4 of r2_centipede is read
scoreboard players add #r2_centipede_cl le.ct 1
title @s actionbar {"text": "Пол вздрагивает, когда переступаешь. Замрёшь — и он замирает.", "color": "gold"}
playsound minecraft:block.sculk_sensor.clicking player @s ~ ~ ~ 0.6 1.6
function last_ember:contract/gen/tend_r2_centipede_m
