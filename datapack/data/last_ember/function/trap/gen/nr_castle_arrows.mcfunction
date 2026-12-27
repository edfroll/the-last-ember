# generated: every second, at castle_arrows, its chunk loaded: built once, the hints while a player is within 24 blocks
execute if score #castle_arrows_bl le.tr matches 0 run function last_ember:trap/gen/build_castle_arrows
execute if entity @a[distance=..24] run function last_ember:trap/gen/hint_castle_arrows
