# generated: the monster of r2_maiden is dead (lab/die)
scoreboard players set #r2_maiden_m le.ct 2
scoreboard players set #r2_maiden_rs le.ct 0
execute as @a[gamemode=!spectator,gamemode=!creative,distance=..24] run function last_ember:contract/gen/part_r2_maiden
function last_ember:contract/gen/done_r2_maiden
