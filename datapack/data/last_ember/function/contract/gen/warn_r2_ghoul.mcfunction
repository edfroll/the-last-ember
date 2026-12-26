# generated: the warning of r2_ghoul (every second)
execute if score #peace le.ct matches 1 run return run scoreboard players set #r2_ghoul_w le.ct 0
scoreboard players remove #r2_ghoul_w le.ct 1
scoreboard players operation #warn le.ct = #r2_ghoul_w le.ct
execute in minecraft:overworld positioned -1272 61 158 run function last_ember:contract/k/harbor_ghoul/warn
execute if score #r2_ghoul_w le.ct matches ..0 run function last_ember:contract/gen/arrive_r2_ghoul
