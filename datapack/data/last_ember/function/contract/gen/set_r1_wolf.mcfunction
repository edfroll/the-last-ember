# generated: the state score of r1_wolf -> storage, the board
execute store result storage last_ember:contracts c.r1_wolf.s int 1 run scoreboard players get #r1_wolf_s le.ct
execute if score #r1_wolf_s le.ct matches 2..4 run scoreboard players set #active le.ct 1
function last_ember:contract/gen/board_r0
