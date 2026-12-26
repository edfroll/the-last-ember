# T-053: nobody near the castle: once a second; every 5 ticks only while a pass has to run out or the King's fight has to end
schedule function last_ember:castle/loop 20t replace
scoreboard players set #slow le.cas 1
execute if entity @a[tag=le.cpass] run scoreboard players set #slow le.cas 0
execute if score #king le.cs matches 1..5 run scoreboard players set #slow le.cas 0
execute if score #slow le.cas matches 1 in minecraft:overworld run return run function last_ember:castle/sec
schedule function last_ember:castle/loop 5t replace
execute as @a[tag=le.cpass] at @s run function last_ember:castle/pass_tick
execute if score #king le.cs matches 1..5 in minecraft:overworld run function last_ember:castle/kg/loop5
scoreboard players add #t20 le.cas 1
execute if score #t20 le.cas matches 4.. in minecraft:overworld run function last_ember:castle/sec
