# generated (T-053): every second while the monster of r1_leshy is counted alive and is not here; #r1_leshy_gn = the seconds. A chunk that is not loaded: it may be there, nothing is counted
execute in minecraft:overworld unless loaded -296 89 -16 run return run scoreboard players set #r1_leshy_gn le.ct 0
execute in minecraft:overworld unless loaded -264 89 16 run return run scoreboard players set #r1_leshy_gn le.ct 0
execute in minecraft:overworld unless loaded -264 89 -48 run return run scoreboard players set #r1_leshy_gn le.ct 0
execute in minecraft:overworld unless loaded -328 89 16 run return run scoreboard players set #r1_leshy_gn le.ct 0
execute in minecraft:overworld unless loaded -328 89 -48 run return run scoreboard players set #r1_leshy_gn le.ct 0
execute unless score #r1_leshy_gn le.ct matches 5.. run return 0
scoreboard players set #r1_leshy_gn le.ct 0
scoreboard players set #r1_leshy_m le.ct 0
scoreboard players set #r1_leshy_w le.ct 0
scoreboard players set #r1_leshy_wt le.ct 0
scoreboard players set #r1_leshy_rs le.ct 0
scoreboard players set #r1_leshy_rt le.ct 0
execute if score #r1_leshy_s le.ct matches 4 run scoreboard players set #r1_leshy_s le.ct 3
function last_ember:contract/gen/set_r1_leshy
