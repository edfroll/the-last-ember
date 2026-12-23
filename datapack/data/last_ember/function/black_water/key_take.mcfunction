# T-043: as the player who takes the Stone of the Black Water: the key through the key system of T-013 (the current generation; got = 1b: the
# Call no longer leads here), the flat stone is empty for good, the weight is on him
execute unless score #key le.bw matches 0 run return 0
scoreboard players set #key le.bw 2
function last_ember:black_water/gen/key_gone
function last_ember:altar/gen/item_stone_black_water with storage last_ember:keys k.stone_black_water
data modify storage last_ember:keys k.stone_black_water.got set value 1b
tag @s add le.bwheavy
effect give @s minecraft:slowness 3 1 true
effect give @s minecraft:weakness 3 0 true
title @s actionbar {"text":"Камень тянет вниз. Нужен огонь.","color":"dark_aqua"}
