# generated: the warning of r1_wolf (every second)
execute if score #peace le.ct matches 1 run return run scoreboard players set #r1_wolf_w le.ct 0
scoreboard players remove #r1_wolf_w le.ct 1
execute if score #r1_wolf_w le.ct matches 15 run execute in minecraft:overworld positioned 128 70 -502 run playsound last_ember:creature.wild_dog.howl hostile @a[distance=..72] ~ ~ ~ 3.5 1
execute if score #r1_wolf_w le.ct matches 7 run execute in minecraft:overworld positioned 128 70 -502 run playsound last_ember:creature.wild_dog.howl hostile @a[distance=..72] ~ ~ ~ 3.5 0.9
execute if score #r1_wolf_w le.ct matches ..0 run function last_ember:contract/gen/arrive_r1_wolf
