# generated: every second, at climb_ledge_6, its chunk loaded: built once, the hints while a player is within 24 blocks
execute if score #climb_ledge_6_bl le.tr matches 0 run function last_ember:trap/gen/build_climb_ledge_6
execute if entity @a[distance=..24] run function last_ember:trap/gen/hint_climb_ledge_6
