# generated: tile 85 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -900 64 -188 -869 95 -157 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -900 96 -188 -869 103 -157 last_ember:healing_vale_faded replace last_ember:healing_vale
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -900 64 -188 -869 95 -157 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -900 96 -188 -869 103 -157 last_ember:healing_vale replace last_ember:healing_vale_faded
scoreboard players operation #bt_chapter2_85 le.bio = #fade_chapter2 le.bio
