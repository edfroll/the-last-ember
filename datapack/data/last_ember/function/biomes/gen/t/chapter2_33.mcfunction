# generated: tile 33 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -996 104 -176 -965 135 -145 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -996 136 -176 -965 143 -145 last_ember:healing_vale_faded replace last_ember:healing_vale
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -996 104 -176 -965 135 -145 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -996 136 -176 -965 143 -145 last_ember:healing_vale replace last_ember:healing_vale_faded
scoreboard players operation #bt_chapter2_33 le.bio = #fade_chapter2 le.bio
