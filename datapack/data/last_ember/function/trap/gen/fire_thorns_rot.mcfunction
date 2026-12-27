# generated: thorns_rot fired by a link or by the admin (any context)
execute unless score #thorns_rot_st le.tr matches 0 run return 0
scoreboard players set #thorns_rot_st le.tr 1
scoreboard players set #any le.tr 1
scoreboard players set #thorns_rot_t le.tr 0
execute positioned -1026 264 -185 run function last_ember:trap/shield_near
