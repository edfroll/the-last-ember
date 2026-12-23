# generated: tile 118 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -836 104 -144 -812 135 -113 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -836 136 -144 -812 143 -113 last_ember:healing_vale_faded replace last_ember:healing_vale
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -836 104 -144 -812 135 -113 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -836 136 -144 -812 143 -113 last_ember:healing_vale replace last_ember:healing_vale_faded
scoreboard players operation #bt_chapter2_118 le.bio = #fade_chapter2 le.bio
