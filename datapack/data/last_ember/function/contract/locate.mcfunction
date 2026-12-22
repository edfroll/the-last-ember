# @s at itself: the cell of the index (64-block cells, coordinates offset by 8192) -> the contracts whose clues, bait, circle or twins reach it
# (T-040: the cell from the zones' check of the last 5 ticks, else read here)
scoreboard players operation #pd le.ct = #t le.z
scoreboard players operation #pd le.ct -= @s le.pct
execute unless score #pd le.ct matches 0..5 run function last_ember:zones/locate_me
execute store result storage last_ember:contracts a.x int 1 run scoreboard players get @s le.pcx
execute store result storage last_ember:contracts a.z int 1 run scoreboard players get @s le.pcz
data modify storage last_ember:contracts a.d set value "o"
execute if dimension minecraft:the_nether run data modify storage last_ember:contracts a.d set value "n"
execute if dimension minecraft:the_end run data modify storage last_ember:contracts a.d set value "e"
function last_ember:contract/cell with storage last_ember:contracts a
