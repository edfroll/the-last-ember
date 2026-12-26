# generated: climb_ledge_6 fired by a link or by the admin (any context)
execute unless score #climb_ledge_6_st le.tr matches 0 run return 0
scoreboard players set #climb_ledge_6_st le.tr 1
scoreboard players set #any le.tr 1
scoreboard players set #climb_ledge_6_t le.tr 0
execute positioned -1104 112 -94 run function last_ember:trap/shield_near
