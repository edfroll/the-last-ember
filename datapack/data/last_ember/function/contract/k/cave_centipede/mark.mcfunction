# generated (tools/build/hunt_dp.py): the point it goes to = the nearest it hears (twice in ten ticks)
scoreboard players set #c_has le.hun 1
execute as @a[tag=le.hhd,sort=nearest,limit=1] at @s run tp @e[type=minecraft:marker,tag=le.hcp,limit=1] ~ 60.5 ~
execute as @e[type=minecraft:marker,tag=le.hcp,limit=1] at @s unless entity @s[x=-858.5,z=-240.5,y=0,dy=250,dx=10,dz=10] run function last_ember:contract/k/cave_centipede/clamp
