# generated: tile 15 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -964 64 -188 -933 95 -157 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -964 96 -188 -933 127 -157 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -964 128 -188 -933 143 -157 last_ember:healing_vale_faded replace last_ember:healing_vale
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -964 64 -188 -933 95 -157 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -964 96 -188 -933 127 -157 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -964 128 -188 -933 143 -157 last_ember:healing_vale replace last_ember:healing_vale_faded
scoreboard players operation #bt_chapter2_15 le.bio = #fade_chapter2 le.bio
