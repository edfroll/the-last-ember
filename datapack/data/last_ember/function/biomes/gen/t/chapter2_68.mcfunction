# generated: tile 68 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -932 104 -176 -901 135 -145 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -932 136 -176 -901 143 -145 last_ember:healing_vale_faded replace last_ember:healing_vale
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -932 104 -176 -901 135 -145 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -932 136 -176 -901 143 -145 last_ember:healing_vale replace last_ember:healing_vale_faded
scoreboard players operation #bt_chapter2_68 le.bio = #fade_chapter2 le.bio
