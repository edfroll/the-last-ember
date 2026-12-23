# generated: tile 74 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -932 104 -80 -901 135 -49 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -932 136 -80 -901 143 -49 last_ember:healing_vale_faded replace last_ember:healing_vale
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -932 104 -80 -901 135 -49 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -932 136 -80 -901 143 -49 last_ember:healing_vale replace last_ember:healing_vale_faded
scoreboard players operation #bt_chapter2_74 le.bio = #fade_chapter2 le.bio
