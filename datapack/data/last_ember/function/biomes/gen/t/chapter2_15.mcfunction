# generated: tile 15 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 -64 204 -1200 -33 212 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 -32 204 -1200 -1 212 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 0 204 -1200 31 212 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 32 204 -1200 63 212 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 64 204 -1200 95 212 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 96 204 -1200 127 212 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 128 204 -1200 159 212 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 160 204 -1200 191 212 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 192 204 -1200 223 212 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 224 204 -1200 255 212 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 256 204 -1200 287 212 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 288 204 -1200 319 212 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 -64 204 -1200 -33 212 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 -32 204 -1200 -1 212 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 0 204 -1200 31 212 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 32 204 -1200 63 212 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 64 204 -1200 95 212 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 96 204 -1200 127 212 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 128 204 -1200 159 212 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 160 204 -1200 191 212 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 192 204 -1200 223 212 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 224 204 -1200 255 212 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 256 204 -1200 287 212 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 288 204 -1200 319 212 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
scoreboard players operation #bt_chapter2_15 le.bio = #fade_chapter2 le.bio
