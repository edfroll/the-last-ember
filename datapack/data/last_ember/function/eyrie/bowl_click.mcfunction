# T-044: advancement reward: a player right-clicked the bowl of the spring
advancement revoke @s only last_ember:eyrie/bowl
execute if score #dr le.ey matches 2 run return run function last_ember:eyrie/key_take
execute if score #dr le.ey matches 3 run return 0
execute if score #dr le.ey matches 0 run scoreboard players set #dt le.ey 0
scoreboard players set #dr le.ey 1
title @s actionbar {"text":"Капля за каплей. Дождись.","color":"aqua"}
function last_ember:eyrie/gen/drop
