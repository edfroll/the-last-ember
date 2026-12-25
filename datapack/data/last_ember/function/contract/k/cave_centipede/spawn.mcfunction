# generated (tools/build/hunt_dp.py): the scolopendra under its hall (macro, gen/spawn_<id>)
function last_ember:contract/k/cave_centipede/wipe
$data modify storage last_ember:contracts sp set value {id:"$(id)",n:$(n),hp:$(hp),max:$(max),hpm:$(hpm),dmg:$(dmg),arm:$(arm)}
function last_ember:contract/k/cave_centipede/summon with storage last_ember:contracts sp
execute as @e[tag=le.cnewm] run function last_ember:contract/k/new with storage last_ember:contracts sp

execute as @e[type=minecraft:silverfish,tag=le.hcent,tag=!le.cbuilt] at @s run function last_ember:lab/cent/build
scoreboard players set #c_box le.hun 0
execute as @e[type=minecraft:silverfish,tag=le.hcent] at @s run function last_ember:contract/k/cave_centipede/own_boxes
execute as @e[type=minecraft:silverfish,tag=le.hcent] run scoreboard players set @s le.hus 9
