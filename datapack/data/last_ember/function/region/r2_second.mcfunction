# T-042: once a second: #r2 le.reg = a living player is in Р2. Cells of 64 (coordinate + 8192) / 64: x -1600..-641, z -640..703 (the region
# of death/regions.txt and its borders). `@a` finds a dead player too, `@e[type=player]` does not. Nobody there: this line is all it costs
schedule function last_ember:region/r2_second 20t replace
scoreboard players operation #r2 le.reg = #r2_hold le.reg
execute as @a[scores={le.pcx=103..117,le.pcz=118..138},gamemode=!spectator] at @s if dimension minecraft:overworld if entity @e[type=minecraft:player,distance=..0.1] run scoreboard players set #r2 le.reg 1
execute if score #r2 le.reg matches 0 run return 0
execute if score #r2q le.reg matches 0 run function last_ember:region/r2_quick
execute in minecraft:overworld run function #last_ember:r2/second
