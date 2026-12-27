# generated: pt_scree fired by a link or by the admin (any context)
execute unless score #pt_scree_st le.tr matches 0 run return 0
scoreboard players set #pt_scree_st le.tr 1
scoreboard players set #any le.tr 1
scoreboard players set #pt_scree_t le.tr 0
execute positioned 30 87 -224 run function last_ember:trap/shield_near
