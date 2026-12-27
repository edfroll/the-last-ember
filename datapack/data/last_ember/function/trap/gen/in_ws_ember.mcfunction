# generated: as a player in the area of ws_ember (plate)
execute if score #path_off le.tr matches 1 run return 0
execute if entity @s[tag=le.race.halfling] run return 0
execute positioned -803 72 125 run playsound minecraft:block.stone_pressure_plate.click_on block @a[distance=..14] ~ ~ ~ 0.8 0.9
execute if score #ws_smoke_st le.tr matches 0 run function last_ember:trap/gen/fire_ws_smoke
