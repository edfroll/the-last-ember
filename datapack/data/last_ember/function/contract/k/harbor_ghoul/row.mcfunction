# generated (tools/build/hunt_dp.py): beside the house on piles: is the point in the other row
scoreboard players operation #x le.hun = #g_dz le.hun
scoreboard players operation #x le.hun -= #g_z le.hun
execute if score #x le.hun matches -400..400 run return 0
function last_ember:contract/k/harbor_ghoul/travel_to
