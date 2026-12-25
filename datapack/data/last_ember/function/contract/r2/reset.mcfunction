# generated (tools/build/hunt_dp.py): TEST / admin: no Liv, no props, two vials again (the contracts themselves: contract/reset)
execute as @e[tag=le.livnpc] run function last_ember:contract/r1/gone
scoreboard players set #liv le.ct 0
scoreboard players add #livg le.ct 1
tag @a remove le.holy3
tag @a remove le.livgot
scoreboard players reset @a le.livwin
function last_ember:contract/r2/clear_g
scoreboard players set #dc_g le.ct 1
scoreboard players set #dm_g le.ct 0
function last_ember:contract/r2/clear_c
scoreboard players set #dc_c le.ct 1
scoreboard players set #dm_c le.ct 0
function last_ember:contract/r2/clear_m
scoreboard players set #dc_m le.ct 1
scoreboard players set #dm_m le.ct 0
scoreboard players set #dc_any le.ct 1
