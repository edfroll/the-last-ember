# T-043: once a second while a living player is in Р2 (tag r2/second), in the overworld
function last_ember:black_water/gen/near
execute if score #cv le.bw matches 0 if score #lk le.bw matches 0 run return 0
execute store result score #gt le.bw run time query gametime
execute store result score #df le.bw run difficulty
execute if score #cv le.bw matches 1.. run function last_ember:black_water/gen/caves
execute if score #lk le.bw matches 1.. run function last_ember:black_water/gen/lake
