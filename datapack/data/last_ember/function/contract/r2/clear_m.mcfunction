# generated (tools/build/hunt_dp.py): the props of r2_maiden go: five seconds running, with its place loaded (the entities of a chunk come later than its blocks)
kill @e[type=#last_ember:displays,tag=le.cdh_m]
scoreboard players add #dm_m le.ct 1
execute if score #dm_m le.ct matches 5.. run scoreboard players set #dc_m le.ct 0
execute if score #dc_m le.ct matches 0 run scoreboard players set #dm_m le.ct 0
