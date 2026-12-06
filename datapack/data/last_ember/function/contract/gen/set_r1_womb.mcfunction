# generated: the state score of r1_womb -> storage, the board
execute store result storage last_ember:contracts c.r1_womb.s int 1 run scoreboard players get #r1_womb_s le.ct
execute if score #r1_womb_s le.ct matches 2..4 run scoreboard players set #active le.ct 1
function last_ember:contract/gen/board_r0
