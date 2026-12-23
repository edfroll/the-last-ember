# generated: tile 24 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -996 64 -156 -965 95 -125 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -996 96 -156 -965 127 -125 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -996 128 -156 -965 143 -125 last_ember:healing_vale_faded replace last_ember:healing_vale
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -996 64 -156 -965 95 -125 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -996 96 -156 -965 127 -125 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -996 128 -156 -965 143 -125 last_ember:healing_vale replace last_ember:healing_vale_faded
scoreboard players operation #bt_chapter2_24 le.bio = #fade_chapter2 le.bio
