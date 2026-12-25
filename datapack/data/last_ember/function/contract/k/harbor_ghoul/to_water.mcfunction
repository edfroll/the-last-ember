# generated (tools/build/hunt_dp.py): it is in the water: the head over it, looking for somebody to leap at
data merge entity @s {NoAI:1b,Motion:[0.0d,0.0d,0.0d]}
scoreboard players set @s le.hus 1
scoreboard players set @s le.hut 0
scoreboard players set #g_hide le.hun 0
function last_ember:contract/k/harbor_ghoul/pos
scoreboard players operation #g_dx le.hun = #g_x le.hun
scoreboard players operation #g_dz le.hun = #g_z le.hun
scoreboard players set #g_dy le.hun 6090
execute if score #g_leap le.hun matches ..20 run scoreboard players set #g_leap le.hun 20
