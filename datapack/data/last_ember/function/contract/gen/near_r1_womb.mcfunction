# generated: as a player in a cell of r1_womb (state 2..4), every 5 ticks
scoreboard players set #ch le.ct 0
execute if predicate last_ember:sneaking run scoreboard players set #ch le.ct 1
execute if entity @s[tag=le.class.ranger] run scoreboard players set #ch le.ct 2
execute if score #ch le.ct matches 1.. run function last_ember:contract/pn
execute if score #ch le.ct matches 1.. run function last_ember:contract/gen/nr_r1_womb
execute if score #r1_womb_s le.ct matches 3 if score #r1_womb_m le.ct matches 0 if score #r1_womb_db le.ct matches 1 positioned -346 136 311 if entity @s[distance=..3] if items entity @s weapon.* *[minecraft:custom_data~{le_citem:"r1_remains"}] unless items entity @s weapon.* #last_ember:weapons unless items entity @s weapon.* *[minecraft:custom_data~{le_staff:1}] run scoreboard players set #r1_womb_sb le.ct 1
