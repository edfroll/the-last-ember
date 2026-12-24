# generated: the whole trail of r2_ghoul is read
execute if score #r2_ghoul_s le.ct matches 2 run scoreboard players set #r2_ghoul_s le.ct 3
execute if score #r2_ghoul_s le.ct matches 3 run function last_ember:contract/gen/set_r2_ghoul
