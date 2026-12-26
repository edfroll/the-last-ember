# generated: ws_pit_h fired by a link or by the admin (any context)
execute unless score #ws_pit_h_st le.tr matches 0 run return 0
scoreboard players set #ws_pit_h_st le.tr 1
scoreboard players set #any le.tr 1
scoreboard players set #ws_pit_h_t le.tr 0
