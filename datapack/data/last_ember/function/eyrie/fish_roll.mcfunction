# T-044: one random block of the box 11 x 5 x 11, until 3 woke or the tries are over
scoreboard players remove #tries le.ey 1
execute store result storage last_ember:eyrie r.x int 1 run random value -5..5
execute store result storage last_ember:eyrie r.y int 1 run random value -2..2
execute store result storage last_ember:eyrie r.z int 1 run random value -5..5
function last_ember:eyrie/fish_at with storage last_ember:eyrie r
execute if score #left le.ey matches 1.. if score #tries le.ey matches 1.. run function last_ember:eyrie/fish_roll
