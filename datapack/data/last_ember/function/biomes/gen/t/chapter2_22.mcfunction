# generated: tile 22 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1028 104 -112 -997 135 -81 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1028 136 -112 -997 143 -81 last_ember:healing_vale_faded replace last_ember:healing_vale
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1028 104 -112 -997 135 -81 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1028 136 -112 -997 143 -81 last_ember:healing_vale replace last_ember:healing_vale_faded
scoreboard players operation #bt_chapter2_22 le.bio = #fade_chapter2 le.bio
