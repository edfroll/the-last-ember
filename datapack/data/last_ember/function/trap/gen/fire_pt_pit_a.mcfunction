# generated: pt_pit_a fired by a link or by the admin (any context)
execute unless score #pt_pit_a_st le.tr matches 0 run return 0
scoreboard players set #pt_pit_a_st le.tr 1
scoreboard players set #any le.tr 1
scoreboard players set #pt_pit_a_t le.tr 0
