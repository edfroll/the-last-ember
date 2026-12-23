# T-045: as/at a player in the Harbor by night, once a second, one time in two: up to 3 bubbles over the water near him (the faded biome has its own)
execute store result score #b le.hb run random value 1..16
execute if score #b le.hb matches 9.. run return 0
execute if score #b le.hb matches 1 positioned ~5 62 ~2 run return run function last_ember:harbor/bubble
execute if score #b le.hb matches 2 positioned ~-5 62 ~-2 run return run function last_ember:harbor/bubble
execute if score #b le.hb matches 3 positioned ~2 62 ~-6 run return run function last_ember:harbor/bubble
execute if score #b le.hb matches 4 positioned ~-2 62 ~6 run return run function last_ember:harbor/bubble
execute if score #b le.hb matches 5 positioned ~8 62 ~-5 run return run function last_ember:harbor/bubble
execute if score #b le.hb matches 6 positioned ~-8 62 ~5 run return run function last_ember:harbor/bubble
execute if score #b le.hb matches 7 positioned ~5 62 ~8 run return run function last_ember:harbor/bubble
execute positioned ~-5 62 ~-8 run function last_ember:harbor/bubble
