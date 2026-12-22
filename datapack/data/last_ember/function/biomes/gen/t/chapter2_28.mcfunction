# generated: tile 28 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -932 64 -188 -901 95 -157 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -932 96 -188 -901 127 -157 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -932 128 -188 -901 143 -157 last_ember:healing_vale_faded replace last_ember:healing_vale
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -932 64 -188 -901 95 -157 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -932 96 -188 -901 127 -157 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -932 128 -188 -901 143 -157 last_ember:healing_vale replace last_ember:healing_vale_faded
scoreboard players operation #bt_chapter2_28 le.bio = #fade_chapter2 le.bio
