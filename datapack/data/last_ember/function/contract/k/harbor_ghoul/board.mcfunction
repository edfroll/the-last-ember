# generated (tools/build/hunt_dp.py): le.hus 4: on the boards the vanilla AI of a drowned leads it
scoreboard players operation #t4 le.l = #gt le.l
scoreboard players operation #t4 le.l %= #4 le.l
execute if score #t4 le.l matches 0..1 run function last_ember:lab/move
execute if score @s le.lst matches 90.. run function last_ember:contract/k/harbor_ghoul/step
execute if score @s le.lcd matches ..0 if entity @a[gamemode=!spectator,gamemode=!creative,distance=..2.8] run function last_ember:contract/k/harbor_ghoul/swing
execute if block ~ ~0.4 ~ minecraft:water run return run function last_ember:contract/k/harbor_ghoul/fell
execute if score #t10 le.ct matches 0 run function last_ember:contract/k/harbor_ghoul/board10
