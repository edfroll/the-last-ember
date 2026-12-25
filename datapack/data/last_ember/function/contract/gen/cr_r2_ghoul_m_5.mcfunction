# generated: the clue m 5 of r2_ghoul is read
scoreboard players add #r2_ghoul_cl le.ct 1
title @s actionbar {"text": "Доски изодраны снизу. Там, куда достаёт свет с маяка, они целые.", "color": "gold"}
playsound minecraft:block.sculk_sensor.clicking player @s ~ ~ ~ 0.6 1.6
function last_ember:contract/gen/tend_r2_ghoul_m
