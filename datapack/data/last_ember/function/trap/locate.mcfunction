# @s at itself: the cell of the index (64-block cells, coordinates offset by 8192) -> the traps whose area reaches it check this player
# (T-040: the cell from the zones' check of this tick, else read here)
execute unless score @s le.pct = #t le.z run function last_ember:zones/locate_me
execute store result storage last_ember:traps a.x int 1 run scoreboard players get @s le.pcx
execute store result storage last_ember:traps a.z int 1 run scoreboard players get @s le.pcz
data modify storage last_ember:traps a.d set value "o"
execute if dimension minecraft:the_nether run data modify storage last_ember:traps a.d set value "n"
execute if dimension minecraft:the_end run data modify storage last_ember:traps a.d set value "e"
function last_ember:trap/cell with storage last_ember:traps a
