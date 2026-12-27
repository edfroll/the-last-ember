# T-027: every 5 ticks: the buttons of the keeper's windows; every 10 ticks the souls of the spyglass and the Magister's weapon (cemetery/ten); every
# second the rest (cemetery/second)
# (T-053: #near from cemetery/second; nobody near and the Magister not awake: once a second, all of it)
execute if score #near le.cem matches 0 unless score #mg le.cem matches 1 run return run function last_ember:cemetery/far
schedule function last_ember:cemetery/loop 5t replace
execute as @a[scores={le.ctrig=1..}] at @s run function last_ember:cemetery/trig
scoreboard players add #t10 le.cem 1
execute if score #t10 le.cem matches 2.. in minecraft:overworld run function last_ember:cemetery/ten
