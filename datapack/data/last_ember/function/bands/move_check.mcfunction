# T-036: every second: the step of the band when its time came (#t): routed - it stands up in the next camp (full); not routed - it moves
# on to the next camp (the killed refilled). Only with no player within 64 of the next camp (and, moving, of the old one).
execute if score #done le.bd matches 1 run return 0
execute if score #gt le.bd < #t le.bd run return 0
scoreboard players operation #nx le.bd = #camp le.bd
scoreboard players operation #nx le.bd %= #3 le.bd
scoreboard players add #nx le.bd 1
execute in minecraft:overworld unless function last_ember:bands/gen/free_next run return 0
execute if score #routed le.bd matches 0 in minecraft:overworld unless function last_ember:bands/gen/free_cur run return 0
scoreboard players operation #camp le.bd = #nx le.bd
scoreboard players set #routed le.bd 0
scoreboard players set #st le.bd 0
scoreboard players add #g le.bd 1
scoreboard players set #a1 le.bd 1
scoreboard players set #a2 le.bd 1
scoreboard players set #a3 le.bd 1
scoreboard players set #a4 le.bd 1
scoreboard players set #a5 le.bd 1
scoreboard players set #m1 le.bd 0
scoreboard players set #m2 le.bd 0
scoreboard players set #m3 le.bd 0
scoreboard players set #m4 le.bd 0
scoreboard players set #m5 le.bd 0
function last_ember:bands/count
scoreboard players operation #t le.bd = #gt le.bd
scoreboard players operation #t le.bd += #72000 le.bd
scoreboard players add #moves le.bd 1
function last_ember:bands/save
