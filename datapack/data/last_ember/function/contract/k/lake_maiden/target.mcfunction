# generated (tools/build/hunt_dp.py): the nearest one (during the ritual: not who stands in the circle)
tag @a remove le.htm
execute if score #r2_maiden_rs le.ct matches 0 run tag @p[gamemode=!spectator,gamemode=!creative,distance=..40] add le.htm
execute if score #r2_maiden_rs le.ct matches 1.. as @a[gamemode=!spectator,gamemode=!creative,distance=..40,sort=nearest] at @s positioned -937 53 -194 unless entity @s[distance=..3.01] unless entity @a[tag=le.htm] run tag @s add le.htm
