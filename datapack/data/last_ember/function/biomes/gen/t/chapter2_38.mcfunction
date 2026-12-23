# generated: tile 38 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -996 64 -92 -965 95 -61 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -996 96 -92 -965 103 -61 last_ember:healing_vale_faded replace last_ember:healing_vale
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -996 64 -92 -965 95 -61 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -996 96 -92 -965 103 -61 last_ember:healing_vale replace last_ember:healing_vale_faded
scoreboard players operation #bt_chapter2_38 le.bio = #fade_chapter2 le.bio
