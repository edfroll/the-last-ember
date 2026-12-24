# generated (tools/build/hunt_dp.py): it was hurt: 30 health since the last dive make it dive; in light it is hurt more
scoreboard players operation #g_loss le.hun += #d le.ct
scoreboard players set #g_farh le.hun 1
execute if score #g_lit le.hun matches 1 run function last_ember:contract/m/more {p:25}
