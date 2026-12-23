# as a player in a boat on the lake: 8 s over the deep and they come up
scoreboard players set @s le.bwd 0
execute if score #o le.bw matches 0 run return run scoreboard players set @s le.bwb 0
scoreboard players add @s le.bwb 1
execute if score @s le.bwb matches 9.. run function last_ember:black_water/rise
