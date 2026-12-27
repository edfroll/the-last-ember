# at the hearth position (macro i): the standard bonfire of its variant + interactions; eternal (main) bonfires are lit from the start
$scoreboard players set #i le.e $(i)
$data modify storage last_ember:bt b set from storage last_ember:bonfires by.b$(i)
function last_ember:bonfire/build_variant with storage last_ember:bt b
# T-053: the pad of the bonfire 19 is no wider than the air it clears: its rail, seats and barrel stand again
execute if score #i le.e matches 19 run function last_ember:climb/gen/pad
$data modify storage last_ember:bonfires by.b$(i).built set value 1b
$data modify storage last_ember:bonfires by.b$(i).lv set value 0b
$execute if data storage last_ember:bonfires by.b$(i){eternal:1b} run function last_ember:bonfire/set_lit with storage last_ember:bonfires by.b$(i)
$execute if data storage last_ember:bonfires by.b$(i){state:1} run function last_ember:bonfire/set_lit with storage last_ember:bonfires by.b$(i)
