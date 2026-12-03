# T-036: a player clicked the grain bin in the cellar: it is pushed aside for good (storage last_ember:mill open 1)
advancement revoke @s only last_ember:bands/bin
execute if score #mo le.bd matches 1 run return 0
scoreboard players set #mo le.bd 1
function last_ember:bands/save
execute in minecraft:overworld run function last_ember:bands/gen/bin_open
