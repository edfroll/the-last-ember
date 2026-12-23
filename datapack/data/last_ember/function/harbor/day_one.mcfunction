# T-045: as/at one of ours far from everybody: gone, while there are too many
execute if score #over le.hb matches ..0 run return 0
scoreboard players remove #over le.hb 1
function last_ember:harbor/vanish
