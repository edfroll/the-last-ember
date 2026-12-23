# generated: tile 39 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -996 104 -80 -965 135 -49 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -996 136 -80 -965 143 -49 last_ember:healing_vale_faded replace last_ember:healing_vale
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -996 104 -80 -965 135 -49 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -996 136 -80 -965 143 -49 last_ember:healing_vale replace last_ember:healing_vale_faded
scoreboard players operation #bt_chapter2_39 le.bio = #fade_chapter2 le.bio
