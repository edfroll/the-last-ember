# generated (tools/build/hunt_dp.py): the props of r2_centipede go: five seconds running, with its place loaded (the entities of a chunk come later than its blocks)
kill @e[type=#last_ember:displays,tag=le.cdh_c]
scoreboard players add #dm_c le.ct 1
execute if score #dm_c le.ct matches 5.. run scoreboard players set #dc_c le.ct 0
execute if score #dc_c le.ct matches 0 run scoreboard players set #dm_c le.ct 0
