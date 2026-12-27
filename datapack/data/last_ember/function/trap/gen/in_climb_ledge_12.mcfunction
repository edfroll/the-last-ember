# generated: as a player in the area of climb_ledge_12 (collapse)
execute if score #path_off le.tr matches 1 run return 0
execute if entity @s[tag=le.race.halfling] run return 0
execute unless score #climb_ledge_12_st le.tr matches 0 run return 0
scoreboard players set #climb_ledge_12_st le.tr 1
scoreboard players set #any le.tr 1
scoreboard players set #climb_ledge_12_t le.tr 0
function last_ember:trap/shield
