# generated: everyone is far away (or it is day / the second player left): the monster of r2_ghoul goes back; nothing of the contract is reset
scoreboard players set #r2_ghoul_rs le.ct 0
scoreboard players set #r2_ghoul_rt le.ct 0
function last_ember:contract/m/vanish
scoreboard players set #r2_ghoul_m le.ct 0
execute if score #r2_ghoul_s le.ct matches 4 run scoreboard players set #r2_ghoul_s le.ct 3
function last_ember:contract/gen/set_r2_ghoul
