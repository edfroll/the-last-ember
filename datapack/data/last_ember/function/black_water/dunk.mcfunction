# as a drowned within 4 of somebody who stands in the shallows, on the hidden bridge or on dry ground: the lake takes it down again
particle minecraft:bubble ~ ~0.5 ~ 0.4 0.4 0.4 0.02 12
execute positioned ~ 43 ~ if block ~ ~ ~ minecraft:water if block ~ ~1 ~ minecraft:water run return run tp @s ~ ~ ~
function last_ember:black_water/vanish
