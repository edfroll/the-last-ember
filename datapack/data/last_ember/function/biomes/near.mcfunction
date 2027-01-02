# T-055: the cell #x #z le.bio of a player: its list of cells with tiles, if there is one
execute if score #x le.bio = #lx le.bio if score #z le.bio = #lz le.bio run return 0
scoreboard players operation #lx le.bio = #x le.bio
scoreboard players operation #lz le.bio = #z le.bio
execute store result storage last_ember:bio c.x int 1 run scoreboard players get #x le.bio
execute store result storage last_ember:bio c.z int 1 run scoreboard players get #z le.bio
function last_ember:biomes/cell with storage last_ember:bio c
