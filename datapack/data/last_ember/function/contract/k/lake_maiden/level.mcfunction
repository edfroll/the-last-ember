# generated (tools/build/hunt_dp.py): how high she is: the ground, the head over the water, or under it
scoreboard players set #t le.hun 5300
execute positioned ~ 52 ~ if block ~ ~ ~ minecraft:water run scoreboard players set #t le.hun 5130
execute if score @s le.hus matches 2 positioned ~ 52 ~ if block ~ ~ ~ minecraft:water run scoreboard players set #t le.hun 5030
execute store result score #y le.hun run data get entity @s Pos[1] 100
execute if score #y le.hun = #t le.hun run return 0
scoreboard players operation #t le.hun -= #y le.hun
execute if score #t le.hun matches 14.. run scoreboard players set #t le.hun 14
execute if score #t le.hun matches ..-14 run scoreboard players set #t le.hun -14
scoreboard players operation #y le.hun += #t le.hun
execute store result entity @s Pos[1] double 0.01 run scoreboard players get #y le.hun
