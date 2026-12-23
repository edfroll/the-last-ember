# generated: tile 8 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1256 -64 108 -1225 -33 139 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1256 -32 108 -1225 -1 139 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1256 0 108 -1225 31 139 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1256 32 108 -1225 63 139 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1256 64 108 -1225 95 139 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1256 96 108 -1225 127 139 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1256 128 108 -1225 159 139 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1256 160 108 -1225 191 139 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1256 192 108 -1225 223 139 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1256 224 108 -1225 255 139 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1256 256 108 -1225 287 139 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -1256 288 108 -1225 319 139 last_ember:rotting_harbor_faded replace last_ember:rotting_harbor
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1256 -64 108 -1225 -33 139 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1256 -32 108 -1225 -1 139 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1256 0 108 -1225 31 139 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1256 32 108 -1225 63 139 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1256 64 108 -1225 95 139 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1256 96 108 -1225 127 139 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1256 128 108 -1225 159 139 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1256 160 108 -1225 191 139 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1256 192 108 -1225 223 139 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1256 224 108 -1225 255 139 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1256 256 108 -1225 287 139 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -1256 288 108 -1225 319 139 last_ember:rotting_harbor replace last_ember:rotting_harbor_faded
scoreboard players operation #bt_chapter2_8 le.bio = #fade_chapter2 le.bio
