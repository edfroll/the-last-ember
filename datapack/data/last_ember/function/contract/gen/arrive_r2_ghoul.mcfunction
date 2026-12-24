# generated: the monster of r2_ghoul arrives (the warning is over)
scoreboard players set #r2_ghoul_w le.ct 1
scoreboard players add #r2_ghoul_wt le.ct 1
execute in minecraft:overworld positioned -1272 61 158 run return run function last_ember:contract/gen/spawn_r2_ghoul
execute in minecraft:overworld positioned -1272 61 158 unless entity @a[gamemode=!spectator,distance=..16] unless function last_ember:contract/seen run return run function last_ember:contract/gen/spawn_r2_ghoul
