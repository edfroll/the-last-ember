# generated (tools/build/hunt_dp.py): le.hus 4: on the boards the vanilla AI of a drowned leads it
execute if score @s le.lst matches 90.. run function last_ember:contract/k/harbor_ghoul/step
execute if score @s le.lcd matches ..0 if entity @a[gamemode=!spectator,gamemode=!creative,distance=..2.8] run function last_ember:contract/k/harbor_ghoul/swing
execute if block ~ ~0.4 ~ minecraft:water run return run function last_ember:contract/k/harbor_ghoul/fell
execute if score #g_m le.hun matches 0 run function last_ember:contract/k/harbor_ghoul/board10
