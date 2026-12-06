# generated: the quest item r1_remains to @s (its current generation); it is in play
data modify storage last_ember:contracts tmp set value {key:"r1_remains"}
data modify storage last_ember:contracts tmp.gen set from storage last_ember:contracts gen.r1_remains
function last_ember:contract/gen/igive_r1_remains with storage last_ember:contracts tmp
scoreboard players set #i_r1_remains le.ct 1
kill @e[type=minecraft:interaction,tag=le.cip_r1_remains]
kill @e[type=minecraft:item_display,tag=le.cid_r1_remains]
