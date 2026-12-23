# generated: tile 18 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1028 64 -124 -997 95 -93 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1028 96 -124 -997 127 -93 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1028 128 -124 -997 143 -93 last_ember:healing_vale_faded replace last_ember:healing_vale
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1028 64 -124 -997 95 -93 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1028 96 -124 -997 127 -93 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1028 128 -124 -997 143 -93 last_ember:healing_vale replace last_ember:healing_vale_faded
scoreboard players operation #bt_chapter2_18 le.bio = #fade_chapter2 le.bio
