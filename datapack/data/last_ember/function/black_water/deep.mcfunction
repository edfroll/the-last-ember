# T-043: as a living player in the box of the lake, every second: the deep water. #o = the deep is under him: water at y 51 half a block to
# every side of him (the shallows, the island and the piles have something there), or he is below 50.5 (under a pile)
execute store result score #y le.bw run data get entity @s Pos[1] 10
scoreboard players set #o le.bw 0
execute if block ~-0.5 51 ~-0.5 minecraft:water if block ~0.5 51 ~-0.5 minecraft:water if block ~-0.5 51 ~0.5 minecraft:water if block ~0.5 51 ~0.5 minecraft:water run scoreboard players set #o le.bw 1
execute if function last_ember:lab/has_vehicle run return run function last_ember:black_water/afloat
scoreboard players set @s le.bwb 0
execute unless block ~ ~ ~ minecraft:water run return run scoreboard players set @s le.bwd 0
execute if score #y le.bw matches ..505 run scoreboard players set #o le.bw 1
execute if function last_ember:black_water/gen/in_passage run scoreboard players set #o le.bw 0
execute if score #o le.bw matches 0 run return run scoreboard players set @s le.bwd 0
scoreboard players add @s le.bwd 1
effect give @s minecraft:darkness 2 0 true
# withering I: 2 s every other second (a new one each second would hurt twice as fast as the vanilla one)
scoreboard players operation #odd le.bw = @s le.bwd
scoreboard players operation #odd le.bw %= #2 le.bw
execute if score #odd le.bw matches 1 if entity @s[tag=!le.race.ashborn,tag=!le.immune] run effect give @s minecraft:wither 2 0 true
execute if score @s le.bwd matches 4.. run function last_ember:black_water/rise
