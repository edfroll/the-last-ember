# generated: the whole trail of r1_womb is read
execute if score #r1_womb_s le.ct matches 2 run scoreboard players set #r1_womb_s le.ct 3
execute if score #r1_womb_s le.ct matches 3 run function last_ember:contract/gen/set_r1_womb
