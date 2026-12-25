# generated (tools/build/hunt_dp.py): every second while its hall is loaded (r2/sec): a body without its carrier (peaceful took it) for 5 s: gone
execute as @e[type=minecraft:silverfish,tag=le.hcent,limit=1] run return run function last_ember:contract/k/cave_centipede/strange
execute unless entity @e[tag=le.hbody,limit=1] run return run scoreboard players set #c_orp le.hun 0
scoreboard players add #c_orp le.hun 1
execute if score #c_orp le.hun matches 5.. run function last_ember:contract/k/cave_centipede/wipe
