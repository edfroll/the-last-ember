# generated: as a player in a cell of r2_centipede (state 2..4), every 5 ticks
scoreboard players set #ch le.ct 0
execute if predicate last_ember:sneaking run scoreboard players set #ch le.ct 1
execute if entity @s[tag=le.class.ranger] run scoreboard players set #ch le.ct 2
execute if score #ch le.ct matches 1.. run function last_ember:contract/pn
execute if score #ch le.ct matches 1.. run function last_ember:contract/gen/nr_r2_centipede
