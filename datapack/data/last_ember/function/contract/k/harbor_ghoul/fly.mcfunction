# generated (tools/build/hunt_dp.py): le.hus 3 and 5: along the arc
scoreboard players operation #g_x le.hun = #g_ex le.hun
scoreboard players operation #g_x le.hun -= #g_sx le.hun
scoreboard players operation #g_x le.hun *= @s le.hut
scoreboard players operation #g_x le.hun /= #g_t le.hun
scoreboard players operation #g_x le.hun += #g_sx le.hun
scoreboard players operation #g_y le.hun = #g_ey le.hun
scoreboard players operation #g_y le.hun -= #g_sy le.hun
scoreboard players operation #g_y le.hun *= @s le.hut
scoreboard players operation #g_y le.hun /= #g_t le.hun
scoreboard players operation #g_y le.hun += #g_sy le.hun
scoreboard players operation #g_z le.hun = #g_ez le.hun
scoreboard players operation #g_z le.hun -= #g_sz le.hun
scoreboard players operation #g_z le.hun *= @s le.hut
scoreboard players operation #g_z le.hun /= #g_t le.hun
scoreboard players operation #g_z le.hun += #g_sz le.hun
scoreboard players operation #y le.hun = #g_t le.hun
scoreboard players operation #y le.hun -= @s le.hut
scoreboard players operation #y le.hun *= @s le.hut
scoreboard players operation #y le.hun *= #4 le.hun
scoreboard players operation #y le.hun *= #g_hh le.hun
scoreboard players operation #y le.hun /= #g_t le.hun
scoreboard players operation #y le.hun /= #g_t le.hun
scoreboard players operation #g_y le.hun += #y le.hun
function last_ember:contract/k/harbor_ghoul/put
particle minecraft:falling_water ~ ~1 ~ 0.4 0.8 0.4 0 4
execute if score #g_now le.hun matches 3 if score #g_hit le.hun matches 0 at @s positioned ~ ~1 ~ if entity @a[gamemode=!spectator,gamemode=!creative,distance=..1.9] at @s run function last_ember:contract/k/harbor_ghoul/leap_hit
execute if score @s le.hut >= #g_t le.hun at @s run function last_ember:contract/k/harbor_ghoul/landed
