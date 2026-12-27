# generated (T-053): every second while the monster of r1_womb is counted alive and is not here; #r1_womb_gn = the seconds. A chunk that is not loaded: it may be there, nothing is counted
execute in minecraft:overworld unless loaded -346 131 315 run return run scoreboard players set #r1_womb_gn le.ct 0
execute in minecraft:overworld unless loaded -314 131 347 run return run scoreboard players set #r1_womb_gn le.ct 0
execute in minecraft:overworld unless loaded -314 131 283 run return run scoreboard players set #r1_womb_gn le.ct 0
execute in minecraft:overworld unless loaded -378 131 347 run return run scoreboard players set #r1_womb_gn le.ct 0
execute in minecraft:overworld unless loaded -378 131 283 run return run scoreboard players set #r1_womb_gn le.ct 0
execute unless score #r1_womb_gn le.ct matches 5.. run return 0
scoreboard players set #r1_womb_gn le.ct 0
scoreboard players set #r1_womb_m le.ct 0
scoreboard players set #r1_womb_w le.ct 0
scoreboard players set #r1_womb_wt le.ct 0
scoreboard players set #r1_womb_rs le.ct 0
scoreboard players set #r1_womb_rt le.ct 0
execute if score #r1_womb_s le.ct matches 4 run scoreboard players set #r1_womb_s le.ct 3
function last_ember:contract/gen/set_r1_womb
