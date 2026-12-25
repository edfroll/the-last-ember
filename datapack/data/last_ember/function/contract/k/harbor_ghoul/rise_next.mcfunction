# generated (tools/build/hunt_dp.py): the next one
execute if score #r le.hun matches 0 positioned -1275.5 63 152.5 unless entity @a[gamemode=!spectator,distance=..6.6] run function last_ember:contract/k/harbor_ghoul/rise_0
execute if score #r le.hun matches 1 positioned -1266.5 63 152.5 unless entity @a[gamemode=!spectator,distance=..6.6] run function last_ember:contract/k/harbor_ghoul/rise_1
execute if score #r le.hun matches 2 positioned -1271.5 63 158.5 unless entity @a[gamemode=!spectator,distance=..6.6] run function last_ember:contract/k/harbor_ghoul/rise_2
execute if score #r le.hun matches 3 positioned -1274.5 63 164.5 unless entity @a[gamemode=!spectator,distance=..6.6] run function last_ember:contract/k/harbor_ghoul/rise_3
execute if score #r le.hun matches 4 positioned -1265.5 63 164.5 unless entity @a[gamemode=!spectator,distance=..6.6] run function last_ember:contract/k/harbor_ghoul/rise_4
execute if score #g_ok le.hun matches 1 run return 1
scoreboard players add #i le.hun 1
scoreboard players add #r le.hun 1
execute if score #r le.hun matches 5.. run scoreboard players set #r le.hun 0
execute if score #i le.hun matches ..4 run return run function last_ember:contract/k/harbor_ghoul/rise_next
function last_ember:contract/k/harbor_ghoul/rise_2
