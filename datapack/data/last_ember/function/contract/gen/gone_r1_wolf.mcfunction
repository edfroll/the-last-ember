# generated (T-053): every second while the monster of r1_wolf is counted alive and is not here; #r1_wolf_gn = the seconds. A chunk that is not loaded: it may be there, nothing is counted
execute in minecraft:overworld unless loaded 117 75 -483 run return run scoreboard players set #r1_wolf_gn le.ct 0
execute in minecraft:overworld unless loaded 149 75 -451 run return run scoreboard players set #r1_wolf_gn le.ct 0
execute in minecraft:overworld unless loaded 149 75 -515 run return run scoreboard players set #r1_wolf_gn le.ct 0
execute in minecraft:overworld unless loaded 85 75 -451 run return run scoreboard players set #r1_wolf_gn le.ct 0
execute in minecraft:overworld unless loaded 85 75 -515 run return run scoreboard players set #r1_wolf_gn le.ct 0
execute unless score #r1_wolf_gn le.ct matches 5.. run return 0
scoreboard players set #r1_wolf_gn le.ct 0
scoreboard players set #r1_wolf_m le.ct 0
scoreboard players set #r1_wolf_w le.ct 0
scoreboard players set #r1_wolf_wt le.ct 0
scoreboard players set #r1_wolf_rs le.ct 0
scoreboard players set #r1_wolf_rt le.ct 0
execute if score #r1_wolf_s le.ct matches 4 run scoreboard players set #r1_wolf_s le.ct 3
function last_ember:contract/gen/set_r1_wolf
