# generated: as a player in the area of ws_pit_f (pit)
execute if score #path_off le.tr matches 1 run return 0
execute if entity @s[tag=le.race.halfling] run return 0
execute unless score #ws_pit_f_st le.tr matches 0 run return 0
scoreboard players set #ws_pit_f_st le.tr 1
scoreboard players set #any le.tr 1
scoreboard players set #ws_pit_f_t le.tr 0
function last_ember:trap/shield
execute positioned -762 71 -240 run playsound minecraft:block.azalea_leaves.break block @a[distance=..12] ~ ~ ~ 1 0.7
