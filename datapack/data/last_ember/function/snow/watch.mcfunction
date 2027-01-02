# T-057: every 5 ticks while somebody carries the tag of the deep snow: out of it he steps as before (wherever he is by now: a teleport, another region)
execute as @a[tag=le.thsnow] at @s unless block ~ ~ ~ minecraft:powder_snow run function last_ember:snow/out
execute if entity @a[tag=le.thsnow] run schedule function last_ember:snow/watch 5t replace
