# generated: tile 109 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -868 104 -48 -837 135 -17 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -868 136 -48 -837 143 -17 last_ember:healing_vale_faded replace last_ember:healing_vale
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -868 104 -48 -837 135 -17 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -868 136 -48 -837 143 -17 last_ember:healing_vale replace last_ember:healing_vale_faded
scoreboard players operation #bt_chapter2_109 le.bio = #fade_chapter2 le.bio
