# generated: as a player in a cell of r1_wolf (state 2..4), every 5 ticks
scoreboard players set #ch le.ct 0
execute if predicate last_ember:sneaking run scoreboard players set #ch le.ct 1
execute if entity @s[tag=le.class.ranger] run scoreboard players set #ch le.ct 2
execute if score #ch le.ct matches 1.. run function last_ember:contract/pn
execute if score #ch le.ct matches 1.. run function last_ember:contract/gen/nr_r1_wolf
execute if score #r1_wolf_s le.ct matches 3 if score #r1_wolf_m le.ct matches 0 positioned 98 77 -477 if entity @s[distance=..3] unless items entity @s weapon.* #last_ember:weapons unless items entity @s weapon.* *[minecraft:custom_data~{le_staff:1}] run scoreboard players set #r1_wolf_sb le.ct 1
execute if score #r1_wolf_s le.ct matches 4 positioned 96 79 -490 if entity @s[distance=..3] run function last_ember:contract/gen/incircle_r1_wolf
