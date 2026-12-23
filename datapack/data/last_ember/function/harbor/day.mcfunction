# T-045: by day: ours beyond #cap go, those further than 24 from everybody
execute store result score #over le.hb if entity @e[type=minecraft:drowned,tag=le.hbd]
scoreboard players operation #over le.hb -= #cap le.hb
execute if score #over le.hb matches 1.. as @e[type=minecraft:drowned,tag=le.hbd] at @s unless entity @a[gamemode=!spectator,distance=..24] run function last_ember:harbor/day_one
