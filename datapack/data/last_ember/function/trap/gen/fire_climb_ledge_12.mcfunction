# generated: climb_ledge_12 fired by a link or by the admin (any context)
execute unless score #climb_ledge_12_st le.tr matches 0 run return 0
scoreboard players set #climb_ledge_12_st le.tr 1
scoreboard players set #any le.tr 1
scoreboard players set #climb_ledge_12_t le.tr 0
execute positioned -1086 151 -95 run function last_ember:trap/shield_near
