# generated: tile 33 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -964 32 -212 -933 63 -184 last_ember:black_lake_healed replace last_ember:black_lake
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -964 64 -212 -933 79 -184 last_ember:black_lake_healed replace last_ember:black_lake
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -964 32 -212 -933 63 -184 last_ember:black_lake replace last_ember:black_lake_healed
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -964 64 -212 -933 79 -184 last_ember:black_lake replace last_ember:black_lake_healed
scoreboard players operation #bt_chapter2_33 le.bio = #fade_chapter2 le.bio
