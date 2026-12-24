# generated (tools/build/hunt_dp.py): every 10 ticks on the boards: light, water, when to dive
function last_ember:contract/k/harbor_ghoul/light
execute if score #g_lit le.hun matches 1 run attribute @s minecraft:movement_speed modifier add last_ember:hunt_lit -0.3 add_multiplied_total
execute if score #g_lit le.hun matches 0 run attribute @s minecraft:movement_speed modifier remove last_ember:hunt_lit
execute if score #g_lit le.hun matches 1 run particle minecraft:smoke ~ ~1.6 ~ 0.4 0.6 0.4 0.01 6
scoreboard players set #g_wet le.hun 0
execute if function last_ember:contract/k/harbor_ghoul/near_water run scoreboard players set #g_wet le.hun 1
execute if score #g_wet le.hun matches 0 run attribute @s minecraft:movement_speed modifier add last_ember:hunt_dry -0.4 add_multiplied_total
execute if score #g_wet le.hun matches 1 run attribute @s minecraft:movement_speed modifier remove last_ember:hunt_dry
particle minecraft:falling_water ~ ~1.2 ~ 0.4 0.6 0.4 0 3
execute if score #g_lit le.hun matches 0 if score @s le.hut matches 200.. run return run function last_ember:contract/k/harbor_ghoul/dive
execute if score #g_lit le.hun matches 0 if score #g_loss le.hun matches 300.. run return run function last_ember:contract/k/harbor_ghoul/dive
execute if entity @a[gamemode=!spectator,gamemode=!creative,distance=..3.4] run scoreboard players set #g_farh le.hun 0
execute if entity @a[gamemode=!spectator,gamemode=!creative,distance=..3.4] run return run scoreboard players set #g_far le.hun 0
scoreboard players add #g_far le.hun 10
execute if score #g_far le.hun matches 100.. run function last_ember:contract/k/harbor_ghoul/far
