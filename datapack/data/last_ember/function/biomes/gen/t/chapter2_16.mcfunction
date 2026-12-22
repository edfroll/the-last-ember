# generated: tile 16 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -964 64 -156 -933 95 -125 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -964 96 -156 -933 127 -125 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -964 128 -156 -933 143 -125 last_ember:healing_vale_faded replace last_ember:healing_vale
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -964 64 -156 -933 95 -125 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -964 96 -156 -933 127 -125 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -964 128 -156 -933 143 -125 last_ember:healing_vale replace last_ember:healing_vale_faded
scoreboard players operation #bt_chapter2_16 le.bio = #fade_chapter2 le.bio
