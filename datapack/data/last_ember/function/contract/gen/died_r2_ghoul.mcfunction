# generated: the monster of r2_ghoul is dead (lab/die)
scoreboard players set #r2_ghoul_m le.ct 2
scoreboard players set #r2_ghoul_rs le.ct 0
execute as @a[gamemode=!spectator,gamemode=!creative,distance=..24] run function last_ember:contract/gen/part_r2_ghoul
function last_ember:contract/gen/done_r2_ghoul
