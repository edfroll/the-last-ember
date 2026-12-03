# T-036: all five killed: the band is routed; its camp becomes «gone» (bands/gen/sync, when nobody is near); in 24000 ticks it stands up
# in the next camp; after the death of One-Hand (#m.st le.tr 2) this rout is the last
scoreboard players set #routed le.bd 1
scoreboard players set #st le.bd 0
scoreboard players operation #t le.bd = #gt le.bd
scoreboard players operation #t le.bd += #24000 le.bd
scoreboard players add #routs le.bd 1
execute if score #m.st le.tr matches 2 run scoreboard players set #done le.bd 1
function last_ember:bands/save
