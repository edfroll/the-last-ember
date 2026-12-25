# generated (tools/build/hunt_dp.py): le.ls 3 (lab/dying)
execute if score @s le.lt matches 1 if entity @s[tag=!le.hvis] run function last_ember:contract/k/lake_maiden/show
execute if score @s le.lt matches 1 run stopsound @a[distance=..64] hostile last_ember:sfx.mind.cry
execute if score @s le.lt matches 1 run playsound last_ember:creature.water_hag.vo_death_long hostile @a[distance=..64] ~ ~ ~ 1.8 1.2
execute if score @s le.lt matches 12 run function last_ember:lab/lie
execute if score @s le.lt matches 12 run playsound last_ember:creature.water_hag.bodyfall hostile @a[distance=..64] ~ ~ ~ 1.2 1
execute if score @s le.lt matches 30..69 if block ~ ~0.2 ~ minecraft:water run tp @s ~ ~-0.06 ~
execute if score @s le.lt matches 30..69 unless block ~ ~0.2 ~ minecraft:water run tp @s ~ ~-0.025 ~
execute if score @s le.lt matches 70.. run function last_ember:lab/remove
