# generated (tools/build/hunt_dp.py): there is no board to land on near him (a roof, a pile): after the third look it does not wait there as a target, 10 s in the deep
scoreboard players set #g_leap le.hun 20
scoreboard players add #g_miss le.hun 1
execute if score #g_miss le.hun matches 3.. run scoreboard players set #g_hid le.hun 200
execute if score #g_miss le.hun matches 3.. run scoreboard players set #g_miss le.hun 0
