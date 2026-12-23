# generated: tile 31 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -996 104 -188 -973 135 -177 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -996 136 -188 -973 143 -177 last_ember:healing_vale_faded replace last_ember:healing_vale
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -996 104 -188 -973 135 -177 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -996 136 -188 -973 143 -177 last_ember:healing_vale replace last_ember:healing_vale_faded
scoreboard players operation #bt_chapter2_31 le.bio = #fade_chapter2 le.bio
