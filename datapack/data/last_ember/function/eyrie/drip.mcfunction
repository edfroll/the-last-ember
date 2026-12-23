# T-044: a second of the count (a living player is in the grotto): the waves at 20, 80 and 140 s, full at 180 s
scoreboard players add #dt le.ey 1
scoreboard players operation #q le.ey = #dt le.ey
scoreboard players operation #q le.ey %= #4 le.ey
execute if score #q le.ey matches 0 run function last_ember:eyrie/gen/drop
execute if score #dt le.ey matches 20 run function last_ember:eyrie/gen/wave
execute if score #dt le.ey matches 80 run function last_ember:eyrie/gen/wave
execute if score #dt le.ey matches 140 run function last_ember:eyrie/gen/wave
execute unless score #dt le.ey matches 180.. run return 0
scoreboard players set #dr le.ey 2
function last_ember:eyrie/gen/full
