# generated: the monster of r1_wolf arrives (the warning is over)
scoreboard players set #r1_wolf_w le.ct 1
scoreboard players add #r1_wolf_wt le.ct 1
execute in minecraft:overworld positioned 128 70 -502 unless entity @a[gamemode=!spectator,distance=..16] unless function last_ember:contract/seen run return run function last_ember:contract/gen/spawn_r1_wolf
execute in minecraft:overworld positioned 127 75 -483 unless entity @a[gamemode=!spectator,distance=..16] unless function last_ember:contract/seen run return run function last_ember:contract/gen/spawn_r1_wolf
execute in minecraft:overworld positioned 128 78 -464 unless entity @a[gamemode=!spectator,distance=..16] unless function last_ember:contract/seen run return run function last_ember:contract/gen/spawn_r1_wolf
execute if score #r1_wolf_wt le.ct matches 15.. in minecraft:overworld positioned 123 77 -462 unless entity @a[gamemode=!spectator,distance=..16] run return run function last_ember:contract/gen/spawn_r1_wolf
