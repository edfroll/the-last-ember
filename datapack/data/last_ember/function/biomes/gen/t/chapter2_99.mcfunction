# generated: tile 99 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -880 104 -188 -849 135 -177 last_ember:healing_vale_faded replace last_ember:healing_vale
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -880 136 -188 -849 143 -177 last_ember:healing_vale_faded replace last_ember:healing_vale
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -880 104 -188 -849 135 -177 last_ember:healing_vale replace last_ember:healing_vale_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -880 136 -188 -849 143 -177 last_ember:healing_vale replace last_ember:healing_vale_faded
scoreboard players operation #bt_chapter2_99 le.bio = #fade_chapter2 le.bio
