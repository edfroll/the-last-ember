# generated: every second, at fens_ambush, its chunk loaded: built once, the hints while a player is within 24 blocks
execute if score #fens_ambush_bl le.tr matches 0 run function last_ember:trap/gen/build_fens_ambush
execute if entity @a[distance=..24] run function last_ember:trap/gen/hint_fens_ambush
