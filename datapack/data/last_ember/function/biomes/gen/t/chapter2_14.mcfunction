# generated: tile 14 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 -64 172 -1200 -33 203 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 -32 172 -1200 -1 203 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 0 172 -1200 31 203 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 32 172 -1200 63 203 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 64 172 -1200 95 203 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 96 172 -1200 127 203 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 128 172 -1200 159 203 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 160 172 -1200 191 203 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 192 172 -1200 223 203 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 224 172 -1200 255 203 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 256 172 -1200 287 203 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1224 288 172 -1200 319 203 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 -64 172 -1200 -33 203 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 -32 172 -1200 -1 203 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 0 172 -1200 31 203 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 32 172 -1200 63 203 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 64 172 -1200 95 203 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 96 172 -1200 127 203 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 128 172 -1200 159 203 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 160 172 -1200 191 203 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 192 172 -1200 223 203 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 224 172 -1200 255 203 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 256 172 -1200 287 203 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1224 288 172 -1200 319 203 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
scoreboard players operation #bt_chapter2_14 le.bio = #fade_chapter2 le.bio
