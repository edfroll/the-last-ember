# generated (tools/build/hunt_dp.py): the point stays inside the hall, two from its walls
execute store result score #x le.hun run data get entity @e[type=minecraft:marker,tag=le.hcp,limit=1] Pos[0] 100
execute if score #x le.hun matches ..-85850 run scoreboard players set #x le.hun -85850
execute if score #x le.hun matches -84750.. run scoreboard players set #x le.hun -84750
execute store result entity @e[type=minecraft:marker,tag=le.hcp,limit=1] Pos[0] double 0.01 run scoreboard players get #x le.hun
execute store result score #x le.hun run data get entity @e[type=minecraft:marker,tag=le.hcp,limit=1] Pos[2] 100
execute if score #x le.hun matches ..-24050 run scoreboard players set #x le.hun -24050
execute if score #x le.hun matches -22950.. run scoreboard players set #x le.hun -22950
execute store result entity @e[type=minecraft:marker,tag=le.hcp,limit=1] Pos[2] double 0.01 run scoreboard players get #x le.hun
data modify entity @e[type=minecraft:marker,tag=le.hcp,limit=1] Pos[1] set value 60.5d
