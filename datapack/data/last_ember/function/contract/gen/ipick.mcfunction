# generated: a click on the interaction of a quest item at its home (le.clicker on the player); #ck = the item
execute as @e[type=minecraft:interaction,tag=le.cip_r1_ring,distance=..8] if function last_ember:bonfire/is_mine run scoreboard players set #ck le.ct 1
execute if score #ck le.ct matches 1 if score #i_r1_ring le.ct matches 2 run function last_ember:contract/gen/item_r1_ring
execute as @e[type=minecraft:interaction,tag=le.cip_r1_remains,distance=..8] if function last_ember:bonfire/is_mine run scoreboard players set #ck le.ct 2
execute if score #ck le.ct matches 2 if score #i_r1_remains le.ct matches 2 run function last_ember:contract/gen/item_r1_remains
execute as @e[type=minecraft:interaction,tag=le.cip_r2_ribbon,distance=..8] if function last_ember:bonfire/is_mine run scoreboard players set #ck le.ct 3
execute if score #ck le.ct matches 3 if score #i_r2_ribbon le.ct matches 2 run function last_ember:contract/gen/item_r2_ribbon
