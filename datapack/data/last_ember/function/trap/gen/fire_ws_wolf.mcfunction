# generated: ws_wolf fired by a link or by the admin (any context)
execute unless score #ws_wolf_st le.tr matches 0 run return 0
scoreboard players set #ws_wolf_st le.tr 1
scoreboard players set #any le.tr 1
scoreboard players set #ws_wolf_t le.tr 0
