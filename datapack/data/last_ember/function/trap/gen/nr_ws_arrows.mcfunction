# generated: every second, at ws_arrows, its chunk loaded: built once, the hints while a player is within 24 blocks
execute if score #ws_arrows_bl le.tr matches 0 run function last_ember:trap/gen/build_ws_arrows
execute if entity @a[distance=..24] run function last_ember:trap/gen/hint_ws_arrows
