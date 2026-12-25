# generated (tools/build/hunt_dp.py): le.hus 6: above the ground
execute if score #c_up le.hun matches ..0 run return run function last_ember:contract/k/cave_centipede/burrow
execute if score #c_sil le.hun matches 160.. run return run function last_ember:contract/k/cave_centipede/burrow
scoreboard players set @s le.lsp 0
execute if score #c_n le.hun matches 0 run function last_ember:contract/k/cave_centipede/listen
execute if score #c_n le.hun matches 1.. run function last_ember:contract/k/cave_centipede/chase
function last_ember:lab/turn
execute at @s run function last_ember:contract/k/cave_centipede/body
execute if score @s le.lst matches 60.. run function last_ember:lab/fish/step
