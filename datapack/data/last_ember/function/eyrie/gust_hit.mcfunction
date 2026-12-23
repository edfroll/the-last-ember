# T-044: as/at a player who walked on the bridge during a gust: one push to the east, about 2 blocks in 5 ticks (eyrie/push)
tag @s add le.eydone
ride @s dismount
scoreboard players set @s le.eyp 5
scoreboard players add #pushed le.ey 1
particle minecraft:gust ~ ~1 ~ 0 0 0 0 1 force @a[distance=..48]
