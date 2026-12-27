# generated: the warning of r1_womb (every second)
execute if score #peace le.ct matches 1 run return run scoreboard players set #r1_womb_w le.ct 0
scoreboard players remove #r1_womb_w le.ct 1
execute if score #r1_womb_w le.ct matches 10 run execute in minecraft:overworld positioned -346 133 315 run playsound last_ember:creature.rotfiend.vo_breath hostile @a[distance=..72] ~ ~ ~ 3.5 1
execute if score #r1_womb_w le.ct matches 5 run execute in minecraft:overworld positioned -346 133 315 run playsound last_ember:creature.rotfiend.vo_breath hostile @a[distance=..72] ~ ~ ~ 3.5 0.9
execute if score #r1_womb_w le.ct matches 1.. in minecraft:overworld positioned -346 133 315 run particle minecraft:bubble_column_up ~ ~0.5 ~ 1 0.2 1 0.05 12
execute if score #r1_womb_w le.ct matches ..0 run function last_ember:contract/gen/arrive_r1_womb
