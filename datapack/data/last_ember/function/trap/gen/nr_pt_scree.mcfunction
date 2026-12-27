# generated: every second, at pt_scree, its chunk loaded: built once, the hints while a player is within 24 blocks
execute if score #pt_scree_bl le.tr matches 0 run function last_ember:trap/gen/build_pt_scree
execute if entity @a[distance=..24] run function last_ember:trap/gen/hint_pt_scree
