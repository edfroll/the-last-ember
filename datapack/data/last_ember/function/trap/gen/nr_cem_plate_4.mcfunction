# generated: every second, at cem_plate_4, its chunk loaded: built once, the hints while a player is within 24 blocks
execute if score #cem_plate_4_bl le.tr matches 0 run function last_ember:trap/gen/build_cem_plate_4
execute if entity @a[distance=..24] run function last_ember:trap/gen/hint_cem_plate_4
