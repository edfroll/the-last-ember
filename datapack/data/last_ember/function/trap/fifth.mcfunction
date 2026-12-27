# every 5 ticks
schedule function last_ember:trap/fifth 5t replace
execute as @a unless score @s le.chop = @s le.chopl at @s run function last_ember:trap/gen/chest_scan
scoreboard players add #t20 le.tr 1
execute if score #t20 le.tr matches 4.. run function last_ember:trap/second
