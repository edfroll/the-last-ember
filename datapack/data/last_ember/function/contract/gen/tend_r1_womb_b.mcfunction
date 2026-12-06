# generated: the end of the branch b of r1_womb
scoreboard players set #r1_womb_db le.ct 1
scoreboard players set #r1_womb_ob le.ct 0
function last_ember:contract/gen/item_r1_remains
execute if score #r1_womb_da le.ct matches 1 if score #r1_womb_db le.ct matches 1 run function last_ember:contract/gen/trail_done_r1_womb
