# T-036: admin (tests): the band in camp 1 full and resting, the other camps gone (the templates follow when nobody is near), the
# prisoner bound, the map again for everybody, the bin closed, the hatch locked; the loot of the camps' containers stays as it is
scoreboard players set #camp le.bd 1
scoreboard players set #routed le.bd 0
scoreboard players set #done le.bd 0
scoreboard players set #st le.bd 0
scoreboard players add #g le.bd 1
scoreboard players set #a1 le.bd 1
scoreboard players set #a2 le.bd 1
scoreboard players set #a3 le.bd 1
scoreboard players set #a4 le.bd 1
scoreboard players set #a5 le.bd 1
function last_ember:bands/count
execute store result score #gt le.bd run time query gametime
scoreboard players operation #t le.bd = #gt le.bd
scoreboard players operation #t le.bd += #72000 le.bd
scoreboard players set #cs1 le.bd -1
scoreboard players set #cs2 le.bd -1
scoreboard players set #cs3 le.bd -1
scoreboard players set #pr le.bd 0
scoreboard players set #mo le.bd 0
scoreboard players set #mv le.bd 0
scoreboard players set #mh le.bd 0
tag @a remove le.bmap
tag @a remove le.bsec
kill @e[tag=le.bpent]
function last_ember:bands/save
