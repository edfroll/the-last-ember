# generated (tools/build/hunt_dp.py): somebody is in the water beside it
tag @s add le.lme
execute as @a[gamemode=!spectator,gamemode=!creative,distance=..2.7,sort=nearest,limit=1] at @s run function last_ember:contract/m/strike
tag @s remove le.lme
scoreboard players set @s le.lcd 30
playsound last_ember:creature.alghoul.attack hostile @a[distance=..64] ~ ~ ~ 1.8 1
