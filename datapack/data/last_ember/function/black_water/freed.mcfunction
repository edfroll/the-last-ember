# the fire takes the weight off
tag @s remove le.bwheavy
effect clear @s minecraft:slowness
effect clear @s minecraft:weakness
title @s actionbar {"text":"Отпустило.","color":"gold"}
playsound minecraft:block.fire.ambient player @s ~ ~ ~ 1 0.8
