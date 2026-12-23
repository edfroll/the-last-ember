# generated: tile 63 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -868 64 -124 -837 95 -93 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -868 96 -124 -837 127 -93 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -868 128 -124 -837 143 -93 last_ember:healing_vale_faded replace last_ember:healing_vale
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -868 64 -124 -837 95 -93 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -868 96 -124 -837 127 -93 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -868 128 -124 -837 143 -93 last_ember:healing_vale replace last_ember:healing_vale_faded
scoreboard players operation #bt_chapter2_63 le.bio = #fade_chapter2 le.bio
