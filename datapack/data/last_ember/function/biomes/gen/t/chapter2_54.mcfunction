# generated: tile 54 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -964 104 -112 -933 135 -81 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -964 136 -112 -933 143 -81 last_ember:healing_vale_faded replace last_ember:healing_vale
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -964 104 -112 -933 135 -81 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -964 136 -112 -933 143 -81 last_ember:healing_vale replace last_ember:healing_vale_faded
scoreboard players operation #bt_chapter2_54 le.bio = #fade_chapter2 le.bio
