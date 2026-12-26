# as/at a creative player or a spectator (zones/run does not ask him): the cell he is in -> his scores le.pcx, le.pcz
function last_ember:zones/locate
scoreboard players operation @s le.pcx = #x le.z
scoreboard players operation @s le.pcz = #zz le.z
