# generated: the state score of r2_maiden -> storage, the board
execute store result storage last_ember:contracts c.r2_maiden.s int 1 run scoreboard players get #r2_maiden_s le.ct
execute if score #r2_maiden_s le.ct matches 2..4 run scoreboard players set #active le.ct 1
function last_ember:contract/gen/board_r0
