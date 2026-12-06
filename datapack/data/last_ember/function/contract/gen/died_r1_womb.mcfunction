# generated: the monster of r1_womb is dead (lab/die)
scoreboard players set #r1_womb_m le.ct 2
scoreboard players set #r1_womb_rs le.ct 0
execute as @a[gamemode=!spectator,gamemode=!creative,distance=..24] run function last_ember:contract/gen/part_r1_womb
function last_ember:contract/gen/done_r1_womb
