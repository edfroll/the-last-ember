# T-045: every second: ours by night, one in 5 s; by day those further than 24 from everybody are gone
execute unless predicate last_ember:night as @e[type=minecraft:drowned,tag=le.hbd] at @s unless entity @a[gamemode=!spectator,distance=..24] run function last_ember:harbor/vanish
execute unless predicate last_ember:night run return 0
scoreboard players add #s5 le.hb 1
execute if score #s5 le.hb matches ..4 run return 0
scoreboard players set #s5 le.hb 0
execute if score #lit le.hb matches 1 run return 0
execute if score #df le.hb matches 0 run return 0
function last_ember:harbor/gen/count
execute if score #own le.hb >= #cap le.hb run return 0
execute if score #all le.hb >= #15 le.hb run return 0
scoreboard players set #try le.hb 10
execute as @r[gamemode=!creative,gamemode=!spectator] at @s run function last_ember:harbor/try
