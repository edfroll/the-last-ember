# generated: every second, at pt_chest, its chunk loaded: built once, the hints while a player is within 24 blocks
execute if score #pt_chest_bl le.tr matches 0 run function last_ember:trap/gen/build_pt_chest
execute if entity @a[distance=..24] run function last_ember:trap/gen/hint_pt_chest
