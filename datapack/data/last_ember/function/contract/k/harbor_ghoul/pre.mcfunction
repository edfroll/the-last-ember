# generated (tools/build/hunt_dp.py): every tick, as it at itself (before the health is looked at): its own movement
execute if score @s le.ls matches 1 run return run function last_ember:contract/k/harbor_ghoul/appear
execute if score #h le.ct matches ..5000 run return 0
execute if score #hurt le.ct matches 1 run function last_ember:contract/k/harbor_ghoul/hurt
scoreboard players operation #g_m le.hun = #gt le.l
scoreboard players operation #g_m le.hun %= #10 le.hun
scoreboard players add @s le.hut 1
execute if score #g_leap le.hun matches 1.. run scoreboard players remove #g_leap le.hun 1
scoreboard players operation #g_now le.hun = @s le.hus
execute if score #g_now le.hun matches 1 run function last_ember:contract/k/harbor_ghoul/lurk
execute if score #g_now le.hun matches 2 run function last_ember:contract/k/harbor_ghoul/telegraph
execute if score #g_now le.hun matches 3 run function last_ember:contract/k/harbor_ghoul/fly
execute if score #g_now le.hun matches 4 run function last_ember:contract/k/harbor_ghoul/board
execute if score #g_now le.hun matches 5 run function last_ember:contract/k/harbor_ghoul/fly
execute if score #g_now le.hun matches 6 run function last_ember:contract/k/harbor_ghoul/under
return 0
