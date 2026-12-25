# generated (tools/build/hunt_dp.py): nobody in reach for 5 s: it leaps from the boards too
scoreboard players set #g_far le.hun 60
tag @a remove le.htg
tag @p[gamemode=!spectator,gamemode=!creative,distance=..24] add le.htg
execute if score #g_leap le.hun matches ..0 unless entity @a[tag=le.htg,distance=..3.4] run function last_ember:contract/k/harbor_ghoul/leap
execute if score @s le.hus matches 3 run return 0
# hurt from where it can neither walk nor leap: it does not stand there as a target, light or not
execute if score #g_farh le.hun matches 1 run function last_ember:contract/k/harbor_ghoul/dive
