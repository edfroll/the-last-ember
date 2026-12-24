# generated (tools/build/hunt_dp.py): 8 and the murk to who has le.hms
tag @s add le.lme
execute as @a[tag=le.hms,limit=1] at @s run function last_ember:contract/m/strike
execute as @a[tag=le.hms,limit=1] at @s run function last_ember:wound/murk
tag @s remove le.lme
tag @a remove le.hms
playsound last_ember:creature.water_hag.vo_attack_short hostile @a[distance=..64] ~ ~ ~ 1.6 1.1
playsound last_ember:creature.water_hag.swoosh hostile @a[distance=..64] ~ ~ ~ 1 1
