# generated: every second, at thorns_rot, its chunk loaded: built once, the hints while a player is within 24 blocks
execute if score #thorns_rot_bl le.tr matches 0 run function last_ember:trap/gen/build_thorns_rot
execute if entity @a[distance=..24] run function last_ember:trap/gen/hint_thorns_rot
