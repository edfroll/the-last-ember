# T-045: at a cell of the sea level: open water?
execute unless block ~ ~ ~ minecraft:water run return 0
execute unless block ~ ~1 ~ #minecraft:air run return 0
scoreboard players add #bub le.hb 1
particle minecraft:underwater ~ 63.3 ~ 1.4 0.3 1.4 0 3 normal @a[distance=..24]
