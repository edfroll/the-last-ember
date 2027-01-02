# T-057: once a second while a living player is in Р3 (tag r3/second, in the overworld). `@e[distance=..0.1]` leaves the dead out: `@a` finds them
execute if score #cold_off le.reg matches 1 run return run scoreboard players set @a le.cold 0
execute store result score #now le.cold run time query gametime
scoreboard players set #snow le.cold 0
execute if predicate last_ember:raining run scoreboard players set #snow le.cold 1
execute as @a[x=-1600,y=-64,z=-1600,dx=3199,dy=2000,dz=729,gamemode=!spectator,gamemode=!creative] at @s if biome ~ ~ ~ #last_ember:cold if entity @e[type=minecraft:player,distance=..0.1] run function last_ember:cold/player
execute as @a[x=-1600,y=-64,z=-1600,dx=3199,dy=2000,dz=729,scores={le.line=1..}] run scoreboard players remove @s le.line 1
