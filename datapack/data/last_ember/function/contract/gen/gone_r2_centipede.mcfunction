# generated (T-053): every second while the monster of r2_centipede is counted alive and is not here; #r2_centipede_gn = the seconds. A chunk that is not loaded: it may be there, nothing is counted
execute in minecraft:overworld unless loaded -854 62 -236 run return run scoreboard players set #r2_centipede_gn le.ct 0
execute in minecraft:overworld unless loaded -822 62 -204 run return run scoreboard players set #r2_centipede_gn le.ct 0
execute in minecraft:overworld unless loaded -822 62 -268 run return run scoreboard players set #r2_centipede_gn le.ct 0
execute in minecraft:overworld unless loaded -886 62 -204 run return run scoreboard players set #r2_centipede_gn le.ct 0
execute in minecraft:overworld unless loaded -886 62 -268 run return run scoreboard players set #r2_centipede_gn le.ct 0
execute unless score #r2_centipede_gn le.ct matches 5.. run return 0
scoreboard players set #r2_centipede_gn le.ct 0
scoreboard players set #r2_centipede_m le.ct 0
scoreboard players set #r2_centipede_w le.ct 0
scoreboard players set #r2_centipede_wt le.ct 0
scoreboard players set #r2_centipede_rs le.ct 0
scoreboard players set #r2_centipede_rt le.ct 0
function last_ember:contract/k/cave_centipede/wipe
execute if score #r2_centipede_s le.ct matches 4 run scoreboard players set #r2_centipede_s le.ct 3
function last_ember:contract/gen/set_r2_centipede
