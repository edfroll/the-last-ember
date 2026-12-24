# generated (tools/build/hunt_dp.py): le.hus 1: every tick in the water
execute if score #g_m le.hun matches 0 run function %last_ember:contract/k/harbor_ghoul%/choose
execute if score #g_m le.hun matches 5 positioned ~ 63 ~ run particle minecraft:bubble_pop ~ ~0.05 ~ 0.6 0.05 0.6 0.02 3 force @a[distance=..40]
function %last_ember:contract/k/harbor_ghoul%/swim
execute if entity @a[tag=le.htg] facing entity @p[tag=le.htg] feet run rotate @s ~ 0
execute if score @s le.lcd matches ..0 if entity @a[%gamemode=!spectator,gamemode=!creative%,distance=..2.7] run function %last_ember:contract/k/harbor_ghoul%/bite
execute if score #g_loss le.hun matches 300.. if score #g_lit le.hun matches 0 run return run function %last_ember:contract/k/harbor_ghoul%/travel
execute if score #g_leap le.hun matches ..0 if score #g_hide le.hun matches 0 if score #g_near le.hun matches 1 run function %last_ember:contract/k/harbor_ghoul%/leap_ready
