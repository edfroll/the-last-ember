# generated: the warning of r2_maiden (every second)
execute if score #peace le.ct matches 1 run return run scoreboard players set #r2_maiden_w le.ct 0
scoreboard players remove #r2_maiden_w le.ct 1
scoreboard players operation #warn le.ct = #r2_maiden_w le.ct
execute in minecraft:overworld positioned -944 51 -213 run function last_ember:contract/k/lake_maiden/warn
execute if score #r2_maiden_w le.ct matches ..0 run function last_ember:contract/gen/arrive_r2_maiden
