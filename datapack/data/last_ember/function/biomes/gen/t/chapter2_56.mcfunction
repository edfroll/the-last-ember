# generated: tile 56 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -836 64 -60 -812 95 -29 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -836 96 -60 -812 127 -29 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -836 128 -60 -812 143 -29 last_ember:healing_vale_faded replace last_ember:healing_vale
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -836 64 -60 -812 95 -29 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -836 96 -60 -812 127 -29 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -836 128 -60 -812 143 -29 last_ember:healing_vale replace last_ember:healing_vale_faded
scoreboard players operation #bt_chapter2_56 le.bio = #fade_chapter2 le.bio
