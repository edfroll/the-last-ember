# generated (tools/build/hunt_dp.py): lab/cent/tick of the sample with half of its small life: a feeler every 10 ticks instead of 4, the claws every 10 instead of 5, only above the ground (every merge of a display is dear)
scoreboard players operation #id le.l = @s le.lnk
tag @s add le.cme
execute as @e[type=minecraft:marker,tag=le.cmark] if score @s le.lnk = #id le.l at @s unless entity @e[type=minecraft:silverfish,tag=le.cme,distance=..0.25] run function last_ember:lab/cent/rec
tag @s remove le.cme
scoreboard players operation #t3 le.l = #gt le.l
scoreboard players operation #t3 le.l %= #3 le.l
execute if score #t3 le.l matches 0 if score @s le.lsp matches 2.. run function last_ember:lab/cent/step
execute if score @s le.lan matches 1.. run return run function last_ember:lab/cent/snap_tick
execute unless score @s le.hus matches 6 run return 0
scoreboard players operation #t5 le.l = #gt le.l
scoreboard players operation #t5 le.l %= #10 le.ct
execute if score #t5 le.l matches 0 run function last_ember:lab/gen/cent_ant_l
execute if score #t5 le.l matches 4 run function last_ember:lab/gen/cent_ant_r
execute if score #t5 le.l matches 6 run function last_ember:lab/gen/cent_claw_chew
