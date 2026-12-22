# as a player: zones/locate, and the cell kept on the player (le.pcx, le.pcz) with the tick of the zones' loop (le.pct = #t le.z): the traps and
# the contracts use it instead of reading the player's NBT again (T-040)
function last_ember:zones/locate
scoreboard players operation @s le.pcx = #x le.z
scoreboard players operation @s le.pcz = #zz le.z
scoreboard players operation @s le.pct = #t le.z
