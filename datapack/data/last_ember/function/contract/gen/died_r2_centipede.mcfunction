# generated: the monster of r2_centipede is dead (lab/die)
scoreboard players set #r2_centipede_m le.ct 2
scoreboard players set #r2_centipede_rs le.ct 0
execute as @a[gamemode=!spectator,gamemode=!creative,distance=..24] run function last_ember:contract/gen/part_r2_centipede
function last_ember:contract/gen/done_r2_centipede
