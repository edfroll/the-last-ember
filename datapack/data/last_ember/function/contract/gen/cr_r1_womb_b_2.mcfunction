# generated: the clue b 2 of r1_womb is read
scoreboard players add #r1_womb_cb le.ct 1
title @s actionbar {"text": "Останки. Оно вернётся за ними, если поднести их к воде.", "color": "gold"}
playsound minecraft:block.sculk_sensor.clicking player @s ~ ~ ~ 0.6 1.6
function last_ember:contract/gen/tend_r1_womb_b
