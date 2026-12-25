# generated (tools/build/hunt_dp.py): it rears up for a blow of the whole body
scoreboard players set @s le.hus 7
scoreboard players set @s le.hut 0
scoreboard players operation #id le.l = @s le.lnk
function last_ember:lab/turn
function last_ember:lab/gen/cent_rear_up
execute at @s run function last_ember:lab/cent/rear_body_up
function last_ember:contract/k/cave_centipede/boxes_up
function last_ember:lab/s/fish_taunt
