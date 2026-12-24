# generated (tools/build/hunt_dp.py): one step toward #g_dx #g_dy #g_dz (0.28 a tick); #g_near 1 = there
scoreboard players operation #x le.hun = #g_dx le.hun
scoreboard players operation #x le.hun -= #g_x le.hun
scoreboard players operation #z le.hun = #g_dz le.hun
scoreboard players operation #z le.hun -= #g_z le.hun
scoreboard players operation #y le.hun = #g_dy le.hun
scoreboard players operation #y le.hun -= #g_y le.hun
scoreboard players set #g_near le.hun 0
execute if score #x le.hun matches -60..60 if score #z le.hun matches -60..60 if score #y le.hun matches -40..40 run scoreboard players set #g_near le.hun 1
execute if score #x le.hun matches 0 if score #z le.hun matches 0 if score #y le.hun matches 0 run return 0
# along z first (free water west of the house), then along x
execute unless score #z le.hun matches -40..40 run scoreboard players set #x le.hun 0
execute if score #x le.hun matches 56.. run scoreboard players set #x le.hun 56
execute if score #x le.hun matches ..-56 run scoreboard players set #x le.hun -56
execute if score #z le.hun matches 56.. run scoreboard players set #z le.hun 56
execute if score #z le.hun matches ..-56 run scoreboard players set #z le.hun -56
execute if score #y le.hun matches 28.. run scoreboard players set #y le.hun 28
execute if score #y le.hun matches ..-28 run scoreboard players set #y le.hun -28
scoreboard players operation #g_x le.hun += #x le.hun
scoreboard players operation #g_y le.hun += #y le.hun
scoreboard players operation #g_z le.hun += #z le.hun
function last_ember:contract/k/harbor_ghoul/put
