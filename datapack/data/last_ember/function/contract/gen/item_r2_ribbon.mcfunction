# generated: the quest item r2_ribbon to @s (its current generation); it is in play
data modify storage last_ember:contracts tmp set value {key:"r2_ribbon"}
data modify storage last_ember:contracts tmp.gen set from storage last_ember:contracts gen.r2_ribbon
function last_ember:contract/gen/igive_r2_ribbon with storage last_ember:contracts tmp
scoreboard players set #i_r2_ribbon le.ct 1
kill @e[type=minecraft:interaction,tag=le.cip_r2_ribbon]
kill @e[type=minecraft:item_display,tag=le.cid_r2_ribbon]
