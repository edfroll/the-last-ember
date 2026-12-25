# generated (tools/build/hunt_dp.py): the slow clocks, every ten ticks
execute if score @s le.lpc matches 1.. run scoreboard players remove @s le.lpc 10
scoreboard players remove @s le.lid 10
execute if score @s le.lid matches ..0 run function last_ember:lab/idle
