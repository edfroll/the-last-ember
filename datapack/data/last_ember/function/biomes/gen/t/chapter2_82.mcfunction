# generated: tile 82 of 'chapter2' (faded when #fade_chapter2 le.bio = 1, else back)
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -900 32 -276 -876 63 -245 last_ember:black_lake_healed replace last_ember:black_lake
execute if score #fade_chapter2 le.bio matches 1 run fillbiome -900 64 -276 -876 79 -245 last_ember:black_lake_healed replace last_ember:black_lake
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -900 32 -276 -876 63 -245 last_ember:black_lake replace last_ember:black_lake_healed
execute unless score #fade_chapter2 le.bio matches 1 run fillbiome -900 64 -276 -876 79 -245 last_ember:black_lake replace last_ember:black_lake_healed
scoreboard players operation #bt_chapter2_82 le.bio = #fade_chapter2 le.bio
