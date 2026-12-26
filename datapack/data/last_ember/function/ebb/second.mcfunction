# T-049: once a second while a living player is in Р2 (tag r2/second), in the overworld: the difficulty and the time; old generations of the
# band go; the members in the band's camp (missing, killed, the rout, the return); the roving; the camps' states; the chart, the notes, the
# oars. The steps of the band are gametimes: what came due while nobody was in Р2 happens at the first second somebody is
execute store result score #df le.eb run difficulty
execute store result score #gt le.eb run time query gametime
execute if score #t le.eb matches 0 run function last_ember:ebb/t_init
execute as @e[tag=le.eb_m] unless score @s le.ebg = #g le.eb run function last_ember:ebb/vanish
# (T-053: the band is asked for only while somebody is within 96 of its camp or it is awake)
scoreboard players set #n96 le.eb 0
function last_ember:ebb/gen/near96
execute if score #n96 le.eb matches 1 run function last_ember:ebb/seats
execute if score #done le.eb matches 1 as @e[tag=le.eb_m] run function last_ember:ebb/vanish
execute if score #n96 le.eb matches 0 unless score #st le.eb matches 1 run scoreboard players set #n96 le.eb -1
execute if score #done le.eb matches 0 if score #routed le.eb matches 0 unless score #n96 le.eb matches -1 run function last_ember:ebb/gen/members
function last_ember:ebb/move_check
function last_ember:ebb/gen/sync
function last_ember:ebb/gen/things
