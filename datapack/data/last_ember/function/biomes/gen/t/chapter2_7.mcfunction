# generated: tile 7 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1288 -64 204 -1257 -33 212 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1288 -32 204 -1257 -1 212 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1288 0 204 -1257 31 212 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1288 32 204 -1257 63 212 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1288 64 204 -1257 95 212 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1288 96 204 -1257 127 212 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1288 128 204 -1257 159 212 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1288 160 204 -1257 191 212 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1288 192 204 -1257 223 212 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1288 224 204 -1257 255 212 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1288 256 204 -1257 287 212 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1288 288 204 -1257 319 212 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1288 -64 204 -1257 -33 212 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1288 -32 204 -1257 -1 212 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1288 0 204 -1257 31 212 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1288 32 204 -1257 63 212 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1288 64 204 -1257 95 212 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1288 96 204 -1257 127 212 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1288 128 204 -1257 159 212 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1288 160 204 -1257 191 212 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1288 192 204 -1257 223 212 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1288 224 204 -1257 255 212 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1288 256 204 -1257 287 212 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1288 288 204 -1257 319 212 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
scoreboard players operation #bt_chapter2_7 le.bio = #fade_chapter2 le.bio
