# generated (tools/build/hunt_dp.py): every second from contract/second
execute if score #active le.ct matches 1.. run function last_ember:contract/r2/deco_all
execute if score #active le.ct matches 0 if score #dc_any le.ct matches 1 run function last_ember:contract/r2/deco_all
execute if score #r2_ghoul_s le.ct matches 2.. as @e[type=minecraft:husk,tag=le.brood_r2_ghoul] at @s run function last_ember:contract/r2/brood_sec
execute if score #r2_maiden_cu le.ct matches 1 run function last_ember:contract/r2/liv_sec
execute if loaded -861 62 -243 if loaded -861 62 -228 if loaded -846 62 -243 if loaded -846 62 -228 run function last_ember:contract/k/cave_centipede/orphan
