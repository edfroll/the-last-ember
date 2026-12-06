# generated: the clue m 3 of r1_womb is read
scoreboard players add #r1_womb_cl le.ct 1
title @s actionbar {"text": "Здесь следы расходятся: слизь уходит к воде, кровь — в камыши.", "color": "gold"}
playsound minecraft:block.sculk_sensor.clicking player @s ~ ~ ~ 0.6 1.6
function last_ember:contract/gen/tend_r1_womb_m
