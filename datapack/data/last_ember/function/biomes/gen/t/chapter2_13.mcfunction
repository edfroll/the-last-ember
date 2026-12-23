# generated: tile 13 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 -64 140 -1200 -33 171 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 -32 140 -1200 -1 171 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 0 140 -1200 31 171 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 32 140 -1200 63 171 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 64 140 -1200 95 171 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 96 140 -1200 127 171 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 128 140 -1200 159 171 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 160 140 -1200 191 171 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 192 140 -1200 223 171 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 224 140 -1200 255 171 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 256 140 -1200 287 171 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 288 140 -1200 319 171 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 -64 140 -1200 -33 171 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 -32 140 -1200 -1 171 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 0 140 -1200 31 171 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 32 140 -1200 63 171 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 64 140 -1200 95 171 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 96 140 -1200 127 171 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 128 140 -1200 159 171 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 160 140 -1200 191 171 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 192 140 -1200 223 171 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 224 140 -1200 255 171 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 256 140 -1200 287 171 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 288 140 -1200 319 171 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
scoreboard players operation #bt_chapter2_13 le.bio = #fade_chapter2 le.bio
