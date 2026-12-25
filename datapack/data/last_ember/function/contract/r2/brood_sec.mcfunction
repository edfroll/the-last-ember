# generated (tools/build/hunt_dp.py): as one of the brood: 10 s in the water: gone (it would turn into a zombie)
execute unless block ~ ~ ~ minecraft:water run return run scoreboard players set @s le.huw 0
scoreboard players add @s le.huw 1
execute if score @s le.huw matches 10.. run function last_ember:contract/m/vanish
