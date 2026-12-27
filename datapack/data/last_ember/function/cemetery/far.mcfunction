# T-053: nobody near the cemetery
schedule function last_ember:cemetery/loop 20t replace
scoreboard players set #t20 le.cem 1
execute in minecraft:overworld run function last_ember:cemetery/ten
