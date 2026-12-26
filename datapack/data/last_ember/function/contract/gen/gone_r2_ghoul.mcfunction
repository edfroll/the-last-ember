# generated (T-053): every second while the monster of r2_ghoul is counted alive and is not here; #r2_ghoul_gn = the seconds. A chunk that is not loaded: it may be there, nothing is counted
execute in minecraft:overworld unless loaded -1272 61 158 run return run scoreboard players set #r2_ghoul_gn le.ct 0
execute in minecraft:overworld unless loaded -1240 61 190 run return run scoreboard players set #r2_ghoul_gn le.ct 0
execute in minecraft:overworld unless loaded -1240 61 126 run return run scoreboard players set #r2_ghoul_gn le.ct 0
execute in minecraft:overworld unless loaded -1304 61 190 run return run scoreboard players set #r2_ghoul_gn le.ct 0
execute in minecraft:overworld unless loaded -1304 61 126 run return run scoreboard players set #r2_ghoul_gn le.ct 0
execute unless score #r2_ghoul_gn le.ct matches 5.. run return 0
scoreboard players set #r2_ghoul_gn le.ct 0
scoreboard players set #r2_ghoul_m le.ct 0
scoreboard players set #r2_ghoul_w le.ct 0
scoreboard players set #r2_ghoul_wt le.ct 0
scoreboard players set #r2_ghoul_rs le.ct 0
scoreboard players set #r2_ghoul_rt le.ct 0
execute if score #r2_ghoul_s le.ct matches 4 run scoreboard players set #r2_ghoul_s le.ct 3
function last_ember:contract/gen/set_r2_ghoul
