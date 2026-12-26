# generated: pt_pit_b fired by a link or by the admin (any context)
execute unless score #pt_pit_b_st le.tr matches 0 run return 0
scoreboard players set #pt_pit_b_st le.tr 1
scoreboard players set #any le.tr 1
scoreboard players set #pt_pit_b_t le.tr 0
