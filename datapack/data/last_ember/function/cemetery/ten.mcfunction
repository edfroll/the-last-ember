# every 10 ticks (cemetery/loop), in the overworld
scoreboard players set #t10 le.cem 0
execute store result score #gt le.cem run time query gametime
execute as @a if score @s le.cspy > #gt le.cem run function last_ember:cemetery/gen/spy
execute if score #mg le.cem matches 1 as @e[type=minecraft:skeleton,tag=le.cmag,limit=1] at @s run function last_ember:cemetery/mag_tick
scoreboard players add #t20 le.cem 1
execute if score #t20 le.cem matches 2.. run scoreboard players set #t20 le.cem 0
execute if score #t20 le.cem matches 0 run function last_ember:cemetery/second
