# generated: traders whose chunk is loaded are put in place once (every second)
execute if score #trader_smith_bl le.tr matches 0 in minecraft:overworld if loaded 58 101 27 run function last_ember:trader/gen/build_smith
execute if score #trader_witch_mother_bl le.tr matches 0 in minecraft:overworld if loaded -401 139 339 run function last_ember:trader/gen/build_witch_mother
execute if score #trader_witch_maiden_bl le.tr matches 0 in minecraft:overworld if loaded -380 139 331 run function last_ember:trader/gen/build_witch_maiden
execute if score #trader_witch_crone_bl le.tr matches 0 in minecraft:overworld if loaded -380 139 348 run function last_ember:trader/gen/build_witch_crone
execute if score #trader_r3_quartermaster_bl le.tr matches 0 in minecraft:overworld if loaded -544 79 -787 run function last_ember:trader/gen/build_r3_quartermaster
execute if score #trader_r1_junk_bl le.tr matches 0 in minecraft:overworld if loaded -318 88 -234 run function last_ember:trader/gen/build_r1_junk
execute if score #trader_r2_falconer_bl le.tr matches 0 in minecraft:overworld if loaded -1026 141 -486 run function last_ember:trader/gen/build_r2_falconer
execute if score #trader_r2_harbor_bl le.tr matches 0 in minecraft:overworld if loaded -1229 63 138 run function last_ember:trader/gen/build_r2_harbor
