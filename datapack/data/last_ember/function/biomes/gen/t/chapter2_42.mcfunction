# generated: tile 42 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -932 32 -244 -901 63 -213 last_ember:black_lake_healed replace last_ember:black_lake
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -932 64 -244 -901 79 -213 last_ember:black_lake_healed replace last_ember:black_lake
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -932 32 -244 -901 63 -213 last_ember:black_lake replace last_ember:black_lake_healed
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -932 64 -244 -901 79 -213 last_ember:black_lake replace last_ember:black_lake_healed
scoreboard players operation #bt_chapter2_42 le.bio = #fade_chapter2 le.bio
