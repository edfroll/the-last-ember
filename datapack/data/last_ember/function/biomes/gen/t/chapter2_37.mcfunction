# generated: tile 37 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -996 104 -112 -965 135 -81 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -996 136 -112 -965 143 -81 last_ember:healing_vale_faded replace last_ember:healing_vale
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -996 104 -112 -965 135 -81 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -996 136 -112 -965 143 -81 last_ember:healing_vale replace last_ember:healing_vale_faded
scoreboard players operation #bt_chapter2_37 le.bio = #fade_chapter2 le.bio
