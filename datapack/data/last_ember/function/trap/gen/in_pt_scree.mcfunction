# generated: as a player in the area of pt_scree (collapse)
execute if score #path_off le.tr matches 1 run return 0
execute if entity @s[tag=le.race.halfling] run return 0
execute unless score #pt_scree_st le.tr matches 0 run return 0
scoreboard players set #pt_scree_st le.tr 1
scoreboard players set #any le.tr 1
scoreboard players set #pt_scree_t le.tr 0
function last_ember:trap/shield
