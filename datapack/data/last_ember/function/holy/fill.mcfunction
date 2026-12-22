# T-042: every 5 ticks while somebody fills a bottle at the font (each has his own count: two do not disturb each other)
execute as @a[scores={le.hlf=1..}] at @s run function last_ember:holy/fill_step
execute if entity @a[scores={le.hlf=1..}] run schedule function last_ember:holy/fill 5t replace
