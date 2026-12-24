# T-048: once a second while a living player is in Р2 (tag r2/second), in the overworld
execute store success score #near le.tu run function last_ember:tunnel/gen/in
execute if score #near le.tu matches 0 run return 0
execute store result score #df le.tu run difficulty
execute store result score #day le.tu run time query time
scoreboard players operation #day le.tu /= #24000 le.tu
function last_ember:tunnel/gen/signs
execute if score #df le.tu matches 0 run return run function last_ember:tunnel/gen/spiders_none
function last_ember:tunnel/gen/spiders
