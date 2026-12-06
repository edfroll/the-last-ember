# generated: nobody within 16 of the circle: Ivar goes home (the next generation: the one by the circle goes)
scoreboard players set #ivar le.ct 2
scoreboard players add #ivg le.ct 1
execute as @e[type=minecraft:villager,tag=le.civar] run function last_ember:contract/r1/gone
kill @e[type=minecraft:interaction,tag=le.cr1i]
execute if loaded 103 78 -488 run function last_ember:contract/r1/gen/ivar_put
