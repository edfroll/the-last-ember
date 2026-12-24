# generated (tools/build/hunt_dp.py): the props of the trails: while the contract is taken and somebody is near
scoreboard players set #dc_any le.ct 0
execute if score #r2_ghoul_s le.ct matches 2..4 positioned -1249 64 166 if entity @a[gamemode=!spectator,distance=..64] if loaded -1230 70 150 if loaded -1274 64 148 run function last_ember:contract/r2/deco_g
execute if score #r2_ghoul_s le.ct matches 2..4 run scoreboard players set #dc_any le.ct 1
execute unless score #r2_ghoul_s le.ct matches 2..4 if score #dc_g le.ct matches 1 run scoreboard players set #dc_any le.ct 1
execute unless score #r2_ghoul_s le.ct matches 2..4 if score #dc_g le.ct matches 1 if loaded -1230 70 150 if loaded -1274 64 148 run function last_ember:contract/r2/clear_g
execute if score #r2_centipede_s le.ct matches 2..4 positioned -843 62 -219 if entity @a[gamemode=!spectator,distance=..64] if loaded -842 73 -194 if loaded -850 62 -225 run function last_ember:contract/r2/deco_c
execute if score #r2_centipede_s le.ct matches 2..4 run scoreboard players set #dc_any le.ct 1
execute unless score #r2_centipede_s le.ct matches 2..4 if score #dc_c le.ct matches 1 run scoreboard players set #dc_any le.ct 1
execute unless score #r2_centipede_s le.ct matches 2..4 if score #dc_c le.ct matches 1 if loaded -842 73 -194 if loaded -850 62 -225 run function last_ember:contract/r2/clear_c
execute if score #r2_maiden_s le.ct matches 2..4 positioned -934 53 -193 if entity @a[gamemode=!spectator,distance=..64] if loaded -900 53 -194 if loaded -941 53 -194 run function last_ember:contract/r2/deco_m
execute if score #r2_maiden_s le.ct matches 2..4 run scoreboard players set #dc_any le.ct 1
execute if score #r2_maiden_cu le.ct matches 1 if score #dc_m le.ct matches 1 positioned -937 53 -194 if entity @a[gamemode=!spectator,distance=..32] run return run scoreboard players set #dc_any le.ct 1
execute unless score #r2_maiden_s le.ct matches 2..4 if score #dc_m le.ct matches 1 run scoreboard players set #dc_any le.ct 1
execute unless score #r2_maiden_s le.ct matches 2..4 if score #dc_m le.ct matches 1 if loaded -900 53 -194 if loaded -941 53 -194 run function last_ember:contract/r2/clear_m
