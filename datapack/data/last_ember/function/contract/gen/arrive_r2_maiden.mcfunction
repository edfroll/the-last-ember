# generated: the monster of r2_maiden arrives (the warning is over)
scoreboard players set #r2_maiden_w le.ct 1
scoreboard players add #r2_maiden_wt le.ct 1
execute in minecraft:overworld positioned -944 51 -213 unless entity @a[gamemode=!spectator,distance=..16] run return run function last_ember:contract/gen/spawn_r2_maiden
execute in minecraft:overworld positioned -951 51 -213 unless entity @a[gamemode=!spectator,distance=..16] run return run function last_ember:contract/gen/spawn_r2_maiden
execute in minecraft:overworld positioned -937 51 -215 unless entity @a[gamemode=!spectator,distance=..16] run return run function last_ember:contract/gen/spawn_r2_maiden
execute in minecraft:overworld positioned -944 51 -213 unless entity @a[gamemode=!spectator,distance=..16] unless function last_ember:contract/seen run return run function last_ember:contract/gen/spawn_r2_maiden
execute in minecraft:overworld positioned -951 51 -213 unless entity @a[gamemode=!spectator,distance=..16] unless function last_ember:contract/seen run return run function last_ember:contract/gen/spawn_r2_maiden
execute in minecraft:overworld positioned -937 51 -215 unless entity @a[gamemode=!spectator,distance=..16] unless function last_ember:contract/seen run return run function last_ember:contract/gen/spawn_r2_maiden
