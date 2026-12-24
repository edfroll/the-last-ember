# T-049: admin (tests): the band in camp 1 full and resting, the other camps gone (the templates follow when nobody is near), the
# chart again for everybody; the loot of the camps' containers stays as it is
scoreboard players set #camp le.eb 1
scoreboard players set #routed le.eb 0
scoreboard players set #done le.eb 0
scoreboard players set #st le.eb 0
scoreboard players add #g le.eb 1
scoreboard players set #a1 le.eb 1
scoreboard players set #a2 le.eb 1
scoreboard players set #a3 le.eb 1
scoreboard players set #a4 le.eb 1
scoreboard players set #a5 le.eb 1
function last_ember:ebb/count
execute store result score #gt le.eb run time query gametime
scoreboard players operation #t le.eb = #gt le.eb
scoreboard players operation #t le.eb += #72000 le.eb
scoreboard players set #cs1 le.eb -1
scoreboard players set #cs2 le.eb -1
scoreboard players set #cs3 le.eb -1
tag @a remove le.ebmap
function last_ember:ebb/save
