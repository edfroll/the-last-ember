# generated: the monster of r1_womb arrives (the warning is over)
scoreboard players set #r1_womb_w le.ct 1
scoreboard players add #r1_womb_wt le.ct 1
execute in minecraft:overworld positioned -346 133 315 run return run function last_ember:contract/gen/spawn_r1_womb
execute in minecraft:overworld positioned -346 133 315 unless entity @a[gamemode=!spectator,distance=..16] unless function last_ember:contract/seen run return run function last_ember:contract/gen/spawn_r1_womb
