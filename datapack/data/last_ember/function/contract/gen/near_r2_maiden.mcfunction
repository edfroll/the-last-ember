# generated: as a player in a cell of r2_maiden (state 2..4), every 5 ticks
scoreboard players set #ch le.ct 0
execute if predicate last_ember:sneaking run scoreboard players set #ch le.ct 1
execute if entity @s[tag=le.class.ranger] run scoreboard players set #ch le.ct 2
execute if score #ch le.ct matches 1.. run function last_ember:contract/pn
execute if score #ch le.ct matches 1.. run function last_ember:contract/gen/nr_r2_maiden
execute if score #r2_maiden_s le.ct matches 4 positioned -937 53 -194 if entity @s[distance=..3] run function last_ember:contract/gen/incircle_r2_maiden
