# generated (tools/build/hunt_dp.py): on all its legs again
scoreboard players set @s le.hus 6
scoreboard players set @s le.hut 0
execute if score #c_box le.hun matches 1 run function last_ember:contract/k/cave_centipede/boxes_back
scoreboard players operation #id le.l = @s le.lnk
function last_ember:lab/gen/cent_rear_back
execute as @e[type=minecraft:marker,tag=le.cmark] if score @s le.lnk = #id le.l run function last_ember:lab/cent/replace
execute store result score #c_slam le.hun run random value 110..170
