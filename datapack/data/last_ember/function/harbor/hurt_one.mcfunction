# T-045: as the one that was hit
execute if score @s le.hbi matches 1 unless score #d1 le.hb matches 1..2 run return run function last_ember:harbor/gen/wake_1
execute if score @s le.hbi matches 2 unless score #d2 le.hb matches 1..2 run return run function last_ember:harbor/gen/wake_2
execute if score @s le.hbi matches 3 unless score #d3 le.hb matches 1..2 run return run function last_ember:harbor/gen/wake_3
execute if score @s le.hbi matches 4 unless score #d4 le.hb matches 1..2 run function last_ember:harbor/gen/wake_4
