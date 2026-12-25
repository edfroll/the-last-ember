# generated (tools/build/hunt_dp.py): to #g_x #g_y #g_z
execute store result storage last_ember:hunt g.x double 0.01 run scoreboard players get #g_x le.hun
execute store result storage last_ember:hunt g.y double 0.01 run scoreboard players get #g_y le.hun
execute store result storage last_ember:hunt g.z double 0.01 run scoreboard players get #g_z le.hun
function last_ember:contract/k/harbor_ghoul/put_m with storage last_ember:hunt g
