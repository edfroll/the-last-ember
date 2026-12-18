# generated: as a player in the area of pt_plate (plate)
execute if score #path_off le.tr matches 1 run return 0
execute if entity @s[tag=le.race.halfling] run return 0
execute positioned 143 110 -375 run playsound minecraft:block.stone_pressure_plate.click_on block @a[distance=..14] ~ ~ ~ 0.8 0.9
execute if score #pt_arrows_st le.tr matches 0 run function last_ember:trap/gen/fire_pt_arrows
