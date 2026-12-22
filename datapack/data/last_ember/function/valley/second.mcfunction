# T-042: once a second while a living player is in Р2 (tag r2/second), in the overworld
scoreboard players enable @a le.ktrig
execute store result score #df le.vl run difficulty
execute store result score #ck le.vl run time query time
scoreboard players operation #day le.vl = #ck le.vl
scoreboard players operation #day le.vl /= #24000 le.vl
function last_ember:valley/gen/rock_hint
function last_ember:valley/gen/skeletons
function last_ember:valley/gen/sheep
function last_ember:valley/gen/stands
function last_ember:valley/gen/brooks
function last_ember:valley/gen/ents_check
function last_ember:valley/gen/fade_sync
