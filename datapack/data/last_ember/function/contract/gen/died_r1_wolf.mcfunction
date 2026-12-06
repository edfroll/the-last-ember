# generated: the monster of r1_wolf is dead (lab/die)
scoreboard players set #r1_wolf_m le.ct 2
scoreboard players set #r1_wolf_rs le.ct 0
execute as @a[gamemode=!spectator,gamemode=!creative,distance=..24] run function last_ember:contract/gen/part_r1_wolf
function last_ember:contract/gen/done_r1_wolf
