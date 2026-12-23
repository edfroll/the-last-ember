# generated: tile 129 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -816 104 -188 -812 135 -177 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -816 136 -188 -812 143 -177 last_ember:healing_vale_faded replace last_ember:healing_vale
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -816 104 -188 -812 135 -177 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -816 136 -188 -812 143 -177 last_ember:healing_vale replace last_ember:healing_vale_faded
scoreboard players operation #bt_chapter2_129 le.bio = #fade_chapter2 le.bio
