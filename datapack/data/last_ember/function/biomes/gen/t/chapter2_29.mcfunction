# generated: tile 29 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1028 64 4 -997 95 27 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1028 96 4 -997 103 27 last_ember:healing_vale_faded replace last_ember:healing_vale
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1028 64 4 -997 95 27 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1028 96 4 -997 103 27 last_ember:healing_vale replace last_ember:healing_vale_faded
scoreboard players operation #bt_chapter2_29 le.bio = #fade_chapter2 le.bio
