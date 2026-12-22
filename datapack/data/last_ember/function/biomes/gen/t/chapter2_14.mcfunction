# generated: tile 14 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -972 104 -200 -948 135 -176 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -972 136 -200 -948 143 -176 last_ember:healing_vale_faded replace last_ember:healing_vale
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -972 104 -200 -948 135 -176 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -972 136 -200 -948 143 -176 last_ember:healing_vale replace last_ember:healing_vale_faded
scoreboard players operation #bt_chapter2_14 le.bio = #fade_chapter2 le.bio
