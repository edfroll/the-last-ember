# T-049: every second: the step of the band when its time came (#t): routed - it stands up in the next camp (full); not routed - it moves
# on to the next camp (the killed refilled). Only with no player within 64 of the next camp (and, moving, of the old one).
execute if score #done le.eb matches 1 run return 0
execute if score #gt le.eb < #t le.eb run return 0
scoreboard players operation #nx le.eb = #camp le.eb
scoreboard players operation #nx le.eb %= #3 le.eb
scoreboard players add #nx le.eb 1
execute in minecraft:overworld unless function last_ember:ebb/gen/free_next run return 0
execute if score #routed le.eb matches 0 in minecraft:overworld unless function last_ember:ebb/gen/free_cur run return 0
scoreboard players operation #camp le.eb = #nx le.eb
scoreboard players set #routed le.eb 0
scoreboard players set #st le.eb 0
scoreboard players add #g le.eb 1
scoreboard players set #a1 le.eb 1
scoreboard players set #a2 le.eb 1
scoreboard players set #a3 le.eb 1
scoreboard players set #a4 le.eb 1
scoreboard players set #a5 le.eb 1
scoreboard players set #m1 le.eb 0
scoreboard players set #m2 le.eb 0
scoreboard players set #m3 le.eb 0
scoreboard players set #m4 le.eb 0
scoreboard players set #m5 le.eb 0
function last_ember:ebb/count
scoreboard players operation #t le.eb = #gt le.eb
scoreboard players operation #t le.eb += #72000 le.eb
scoreboard players add #moves le.eb 1
function last_ember:ebb/save
