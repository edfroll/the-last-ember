# generated (tools/build/hunt_dp.py): TEST / admin: no Liv, no props, two vials again (the contracts themselves: contract/reset)
execute as @e[tag=le.livnpc] run function last_ember:contract/r1/gone
scoreboard players set #liv le.ct 0
scoreboard players add #livg le.ct 1
tag @a remove le.holy3
tag @a remove le.livgot
scoreboard players reset @a le.livwin
function last_ember:contract/r2/clear_g
function last_ember:contract/r2/clear_c
function last_ember:contract/r2/clear_m
