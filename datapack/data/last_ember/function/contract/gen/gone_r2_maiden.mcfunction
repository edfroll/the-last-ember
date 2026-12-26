# generated (T-053): every second while the monster of r2_maiden is counted alive and is not here; #r2_maiden_gn = the seconds. A chunk that is not loaded: it may be there, nothing is counted
execute in minecraft:overworld unless loaded -944 51 -213 run return run scoreboard players set #r2_maiden_gn le.ct 0
execute in minecraft:overworld unless loaded -912 51 -181 run return run scoreboard players set #r2_maiden_gn le.ct 0
execute in minecraft:overworld unless loaded -912 51 -245 run return run scoreboard players set #r2_maiden_gn le.ct 0
execute in minecraft:overworld unless loaded -976 51 -181 run return run scoreboard players set #r2_maiden_gn le.ct 0
execute in minecraft:overworld unless loaded -976 51 -245 run return run scoreboard players set #r2_maiden_gn le.ct 0
execute unless score #r2_maiden_gn le.ct matches 5.. run return 0
scoreboard players set #r2_maiden_gn le.ct 0
scoreboard players set #r2_maiden_m le.ct 0
scoreboard players set #r2_maiden_w le.ct 0
scoreboard players set #r2_maiden_wt le.ct 0
scoreboard players set #r2_maiden_rs le.ct 0
scoreboard players set #r2_maiden_rt le.ct 0
execute if score #r2_maiden_s le.ct matches 4 run scoreboard players set #r2_maiden_s le.ct 3
function last_ember:contract/gen/set_r2_maiden
