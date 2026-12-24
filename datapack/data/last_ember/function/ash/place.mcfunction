# lava at the death spot -> urn; otherwise the nearest safe spot within 8 blocks, else urn
scoreboard players set #done le.e 0
$execute in $(dim) positioned $(x) $(y) $(z) if block ~ ~ ~ minecraft:lava run scoreboard players set #void le.e 1
$execute in $(dim) positioned $(x) $(y) $(z) if block ~ ~1 ~ minecraft:lava run scoreboard players set #void le.e 1
# T-043: dead on the hidden bridge of the Black Lake (nothing free within 8): on the water right over it
$execute if score #void le.e matches 0 if score #x le.e matches -966..-876 if score #z le.e matches -276..-176 if score #y le.e matches 51..53 in $(dim) positioned $(x) 51 $(z) run function last_ember:black_water/trail
# T-047: dead under the water of the Sunken Temple or of its flooded way: in the nearest room with air
$execute if score #void le.e matches 0 if score #done le.e matches 0 if score #x le.e matches -1442..-1379 if score #z le.e matches 6..91 if score #y le.e matches 33..61 in $(dim) if dimension minecraft:overworld run function last_ember:isle/gen/ash
# T-049: dead inside the Black Carrack: in her nearest room with air (dry: where it is)
$execute if score #void le.e matches 0 if score #done le.e matches 0 if score #x le.e matches -1351..-1310 if score #z le.e matches -269..-252 if score #y le.e matches 36..53 in $(dim) if dimension minecraft:overworld run function last_ember:carrack/gen/ash {x:$(x),y:$(y),z:$(z)}
$execute if score #void le.e matches 0 if score #done le.e matches 0 in $(dim) positioned $(x) $(y) $(z) run function last_ember:ash/gen/find_spot
execute if score #done le.e matches 0 run function last_ember:ash/rec_to_urn
