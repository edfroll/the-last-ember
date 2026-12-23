# generated: tile 69 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -836 64 -156 -812 95 -125 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -836 96 -156 -812 127 -125 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -836 128 -156 -812 143 -125 last_ember:healing_vale_faded replace last_ember:healing_vale
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -836 64 -156 -812 95 -125 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -836 96 -156 -812 127 -125 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -836 128 -156 -812 143 -125 last_ember:healing_vale replace last_ember:healing_vale_faded
scoreboard players operation #bt_chapter2_69 le.bio = #fade_chapter2 le.bio
