# T-045: every second: ours in the bay, one in 5 s, at most #cap: 8 by night, 0 by day; in the faded Harbor 12 and 3. By day the ones beyond
# it that are further than 24 from everybody are gone
scoreboard players set #cap le.hb 8
execute if score #faded le.hb matches 1 run scoreboard players set #cap le.hb 12
scoreboard players set #night le.hb 0
execute if predicate last_ember:night run scoreboard players set #night le.hb 1
execute if score #night le.hb matches 0 run scoreboard players set #cap le.hb 0
execute if score #night le.hb matches 0 if score #faded le.hb matches 1 run scoreboard players set #cap le.hb 3
execute if score #night le.hb matches 0 run function last_ember:harbor/day
execute if score #cap le.hb matches 0 run return 0
scoreboard players add #s5 le.hb 1
execute if score #s5 le.hb matches ..4 run return 0
scoreboard players set #s5 le.hb 0
execute if score #lit le.hb matches 1 run return 0
execute if score #df le.hb matches 0 run return 0
function last_ember:harbor/gen/count
execute if score #own le.hb >= #cap le.hb run return 0
execute if score #all le.hb >= #15 le.hb run return 0
scoreboard players set #try le.hb 20
execute as @r[gamemode=!creative,gamemode=!spectator] at @s run function last_ember:harbor/try
