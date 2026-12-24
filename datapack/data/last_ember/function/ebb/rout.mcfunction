# T-049: all five killed: the band is routed; its camp becomes «gone» (ebb/gen/sync, when nobody is near); in 24000 ticks it stands up
# in the next camp; after the death of the mistress of the band (#w.st le.tr 2) this rout is the last
scoreboard players set #routed le.eb 1
scoreboard players set #st le.eb 0
scoreboard players operation #t le.eb = #gt le.eb
scoreboard players operation #t le.eb += #24000 le.eb
scoreboard players add #routs le.eb 1
execute if score #w.st le.tr matches 2 run scoreboard players set #done le.eb 1
function last_ember:ebb/save
