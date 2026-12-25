# generated (tools/build/hunt_dp.py): le.ls 3 (lab/dying)
execute if score @s le.lt matches 1 run playsound last_ember:creature.alghoul.death hostile @a[distance=..64] ~ ~ ~ 2.2 0.8
execute if score @s le.lt matches 1 run attribute @s minecraft:movement_speed modifier remove last_ember:hunt_lit
execute if score @s le.lt matches ..40 if block ~ ~-0.4 ~ #last_ember:blink_pass run tp @s ~ ~-0.4 ~
execute if score @s le.lt matches 12 run function last_ember:lab/lie
execute if score @s le.lt matches 12 run playsound last_ember:creature.alghoul.bodyfall hostile @a[distance=..64] ~ ~ ~ 1.4 0.8
execute if score @s le.lt matches 12 run particle minecraft:item{item:"minecraft:rotten_flesh"} ~ ~0.3 ~ 0.5 0.1 0.5 0.08 14
execute if score @s le.lt matches 30..69 if block ~ ~0.2 ~ minecraft:water run tp @s ~ ~-0.06 ~
execute if score @s le.lt matches 30..69 unless block ~ ~0.2 ~ minecraft:water run tp @s ~ ~-0.025 ~
execute if score @s le.lt matches 70.. run function last_ember:lab/remove
