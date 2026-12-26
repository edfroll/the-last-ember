# T-036: every second: the difficulty and the time; old generations of the band go; the members in the band's camp (missing, killed,
# the rout, the return); the roving (bands/move_check); the camps' states; the prisoner, the map, the notes; the mill near
scoreboard players set #lc le.bd 0
execute store result score #df le.bd run difficulty
execute store result score #gt le.bd run time query gametime
execute if score #t le.bd matches 0 run function last_ember:bands/t_init
execute in minecraft:overworld as @e[tag=le.bnd_r1] unless score @s le.bdg = #g le.bd run function last_ember:bands/vanish
execute if score #n96 le.bd matches 1 in minecraft:overworld run function last_ember:bands/seats
execute if score #done le.bd matches 1 in minecraft:overworld as @e[tag=le.bnd_r1] run function last_ember:bands/vanish
# (T-053: the band is counted while somebody is within 96 of its camp or it is awake)
execute if score #done le.bd matches 0 if score #routed le.bd matches 0 unless score #n96 le.bd matches 0 in minecraft:overworld run function last_ember:bands/gen/members
execute if score #done le.bd matches 0 if score #routed le.bd matches 0 if score #n96 le.bd matches 0 if score #st le.bd matches 1 in minecraft:overworld run function last_ember:bands/gen/members
function last_ember:bands/move_check
execute in minecraft:overworld run function last_ember:bands/gen/sync
execute in minecraft:overworld run function last_ember:bands/gen/prisoner
execute in minecraft:overworld run function last_ember:bands/gen/map
execute in minecraft:overworld run function last_ember:bands/gen/notes
execute in minecraft:overworld store result score #nm le.bd run function last_ember:bands/gen/mill_near
execute if score #nm le.bd matches 1 in minecraft:overworld run function last_ember:bands/gen/mill_sec
scoreboard players set #n96 le.bd 0
execute if score #done le.bd matches 0 if score #routed le.bd matches 0 in minecraft:overworld run function last_ember:bands/near96
