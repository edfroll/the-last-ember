# generated: tile 60 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -964 104 -16 -933 135 15 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -964 136 -16 -933 143 15 last_ember:healing_vale_faded replace last_ember:healing_vale
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -964 104 -16 -933 135 15 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -964 136 -16 -933 143 15 last_ember:healing_vale replace last_ember:healing_vale_faded
scoreboard players operation #bt_chapter2_60 le.bio = #fade_chapter2 le.bio
