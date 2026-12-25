# generated (tools/build/hunt_dp.py): every second tick (contract/r2/tick), as it at itself: its own movement
scoreboard players add @s le.hut 2
execute if score #g_leap le.hun matches 1.. run scoreboard players remove #g_leap le.hun 2
execute if score @s le.hus matches 1 run return run function last_ember:contract/k/harbor_ghoul/lurk
execute if score @s le.hus matches 4 run return run function last_ember:contract/k/harbor_ghoul/board
execute if score @s le.hus matches 6 run return run function last_ember:contract/k/harbor_ghoul/under
execute if score @s le.hus matches 2 run return run function last_ember:contract/k/harbor_ghoul/telegraph
# 3 and 5: in the air, tick by tick (contract/r2/odd has the others)
scoreboard players remove @s le.hut 1
scoreboard players operation #g_now le.hun = @s le.hus
function last_ember:contract/k/harbor_ghoul/fly
