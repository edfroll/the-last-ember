# T-043: as an awake elite of the caves, nobody within 32: back on its point, whole, resting again
function last_ember:black_water/gen/home
data modify entity @s NoAI set value 1b
execute store result entity @s Health float 1 run attribute @s minecraft:max_health get
data modify entity @s Fire set value 0s
tag @s remove le.bwawk
tag @s add le.bwrest
