# generated (tools/build/hunt_dp.py): le.hus 1 and 2: under the floor to where it heard something last (5 blocks a second, 5.8 from half health), or in circles
scoreboard players operation #x le.hun = @s le.hut
scoreboard players operation #x le.hun %= #20 le.hun
execute if score #x le.hun matches 0 positioned ~ 62 ~ run function last_ember:contract/k/cave_centipede/under_sound
execute if score #c_has le.hun matches 0 run function last_ember:contract/k/cave_centipede/circle
execute if score #c_has le.hun matches 1 run scoreboard players set @s le.hus 2
execute if entity @e[type=minecraft:marker,tag=le.hcp,distance=..0.5] run function last_ember:contract/k/cave_centipede/arrived
execute if score @s le.hus matches 3 run return 0
execute unless entity @e[type=minecraft:marker,tag=le.hcp,distance=..0.3] if score #c_has le.hun matches 1 if score #r2_centipede_hf le.ct matches 0 facing entity @e[type=minecraft:marker,tag=le.hcp,limit=1] feet run tp @s ^ ^ ^0.25 ~ 0
execute unless entity @e[type=minecraft:marker,tag=le.hcp,distance=..0.3] if score #c_has le.hun matches 1 if score #r2_centipede_hf le.ct matches 1 facing entity @e[type=minecraft:marker,tag=le.hcp,limit=1] feet run tp @s ^ ^ ^0.29 ~ 0
execute unless entity @e[type=minecraft:marker,tag=le.hcp,distance=..0.3] if score #c_has le.hun matches 0 facing entity @e[type=minecraft:marker,tag=le.hcp,limit=1] feet run tp @s ^ ^ ^0.16 ~ 0
execute at @s run function last_ember:contract/k/cave_centipede/strip
execute at @s run function last_ember:lab/cent/tick
