# generated (tools/build/hunt_dp.py): the props of r2_maiden: 11 displays
execute store result score #dn le.ct if entity @e[type=#last_ember:displays,tag=le.cdh_m]
execute if score #dn le.ct matches 11 run scoreboard players set #dm_m le.ct 0
execute unless score #dn le.ct matches 11 run scoreboard players add #dm_m le.ct 1
# new, or (for 3 s: the entities of a chunk load after its blocks) one is missing or twice there: all again
execute if score #dc_m le.ct matches 0 run scoreboard players set #dm_m le.ct 3
execute if score #dm_m le.ct matches 3.. run function last_ember:contract/r2/put_m
function last_ember:contract/r2/flames
