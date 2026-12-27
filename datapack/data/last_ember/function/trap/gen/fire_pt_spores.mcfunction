# generated: pt_spores fired by a link or by the admin (any context)
execute unless score #pt_spores_st le.tr matches 0 run return 0
execute if score #gt le.e < #pt_spores_cd le.tr run return 0
scoreboard players set #pt_spores_st le.tr 1
scoreboard players set #any le.tr 1
scoreboard players set #pt_spores_t le.tr 0
scoreboard players operation #pt_spores_cd le.tr = #gt le.e
scoreboard players add #pt_spores_cd le.tr 400
