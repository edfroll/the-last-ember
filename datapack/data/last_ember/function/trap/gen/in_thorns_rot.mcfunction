# generated: as a player in the area of thorns_rot (collapse)
execute if score #path_off le.tr matches 1 run return 0
execute if entity @s[tag=le.race.halfling] run return 0
execute unless score #thorns_rot_st le.tr matches 0 run return 0
scoreboard players set #thorns_rot_st le.tr 1
scoreboard players set #any le.tr 1
scoreboard players set #thorns_rot_t le.tr 0
function last_ember:trap/shield
