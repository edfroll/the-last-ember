# generated (tools/build/hunt_dp.py): every tick, as it at itself: all it does (le.ls 0 = under the ground until the fight: 1, nothing else happens)
execute if score @s le.ls matches 0 run return run function last_ember:contract/k/cave_centipede/asleep
execute if score @s le.ls matches 1 run scoreboard players set @s le.ls 0
execute if score #h le.ct matches ..5000 run return 0
execute if score #hurt le.ct matches 1 if score #c_deaf le.hun matches 1 if score #c_amb le.hun matches 1.. run function last_ember:contract/k/cave_centipede/ambushed
scoreboard players set #c_deaf le.hun 0
function last_ember:contract/k/cave_centipede/hear
scoreboard players add @s le.hut 1
execute if score #c_first le.hun matches 1.. run scoreboard players remove #c_first le.hun 1
execute if score #c_cool le.hun matches 1.. run scoreboard players remove #c_cool le.hun 1
execute if score #c_amb le.hun matches 1.. run scoreboard players remove #c_amb le.hun 1
execute if score #c_up le.hun matches 1.. run scoreboard players remove #c_up le.hun 1
scoreboard players operation #c_now le.hun = @s le.hus
execute if score #c_now le.hun matches 1..2 run function last_ember:contract/k/cave_centipede/under
execute if score #c_now le.hun matches 3 run function last_ember:contract/k/cave_centipede/rumble
execute if score #c_now le.hun matches 4 run function last_ember:contract/k/cave_centipede/surfacing
execute if score #c_now le.hun matches 5 run function last_ember:contract/k/cave_centipede/reared
execute if score #c_now le.hun matches 6 run function last_ember:contract/k/cave_centipede/above
execute if score #c_now le.hun matches 7 run function last_ember:contract/k/cave_centipede/slam
execute if score #c_now le.hun matches 8 run function last_ember:contract/k/cave_centipede/burrowing
return 0
