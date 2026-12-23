# T-044: once a second while a living player is in Р2 (tag r2/second), in the overworld
scoreboard players enable @a le.eytrig
execute store result score #df le.ey run difficulty
execute if data storage last_ember:keys k.drop_source{got:1b} run scoreboard players set #dr le.ey 3
execute if score #dr le.ey matches 3 if data storage last_ember:keys k.drop_source{got:0b} run scoreboard players set #dr le.ey 0
function last_ember:eyrie/gen/spring
function last_ember:eyrie/gen/ents
function last_ember:eyrie/gen/grate
function last_ember:eyrie/gen/carts
