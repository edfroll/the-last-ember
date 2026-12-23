# T-045: #n = the chains that still hold; none: the anchor sits down
scoreboard players operation #n le.hb = #c1 le.hb
scoreboard players operation #n le.hb += #c2 le.hb
scoreboard players operation #n le.hb += #c3 le.hb
scoreboard players operation #n le.hb += #c4 le.hb
title @s actionbar {"text":""}
execute if score #n le.hb matches 0 if score #low le.hb matches 0 run function last_ember:harbor/gen/fall
