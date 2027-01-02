# T-056: every tick, only while the cage is under way
execute if score #ride le.wl matches 0 run return 0
scoreboard players add #n le.wl 1
scoreboard players add #t le.wl 1
execute if score #ride le.wl matches 1 if score #t le.wl matches 60.. run function last_ember:wall/gen/depart
execute if score #ride le.wl matches 2 run function last_ember:wall/ride
execute if score #ride le.wl matches 3 run function last_ember:wall/gen/call_tick
execute if score #ride le.wl matches 1.. run schedule function last_ember:wall/tick 1t replace
