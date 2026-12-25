# generated (tools/build/hunt_dp.py): the props of r2_centipede: 39 displays
execute store result score #dn le.ct if entity @e[type=#last_ember:displays,tag=le.cdh_c]
execute if score #dn le.ct matches 39 run scoreboard players set #dm_c le.ct 0
execute unless score #dn le.ct matches 39 run scoreboard players add #dm_c le.ct 1
# new, or (for 3 s: the entities of a chunk load after its blocks) one is missing or twice there: all again
execute if score #dc_c le.ct matches 0 run scoreboard players set #dm_c le.ct 3
execute if score #dm_c le.ct matches 3.. run function last_ember:contract/r2/put_c
