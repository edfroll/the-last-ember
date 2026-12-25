# generated (tools/build/hunt_dp.py): the ticks between: what it does at the full pace
execute if score @s le.hus matches 4 run return run function last_ember:contract/k/cave_centipede/surfacing
execute if score @s le.hus matches 8 run return run function last_ember:contract/k/cave_centipede/burrowing
execute unless score @s le.hus matches 6 run return 0
execute unless score #c_n le.hun matches 1.. run return 0
function last_ember:contract/k/cave_centipede/stride
scoreboard players operation #t3 le.l = #gt le.l
scoreboard players operation #t3 le.l %= #3 le.l
execute unless score @s le.lan matches 1.. unless score #t3 le.l matches 0 run return 0
execute at @s run function last_ember:contract/k/cave_centipede/body
