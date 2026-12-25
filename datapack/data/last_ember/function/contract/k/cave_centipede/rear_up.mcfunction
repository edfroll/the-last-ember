# generated (tools/build/hunt_dp.py): reared up, the pale belly open: the four seconds of the ambush
scoreboard players set @s le.hus 5
scoreboard players set @s le.hut 0
execute store result entity @s Pos[1] double 1 run scoreboard players get #floor le.hun
data merge entity @s {Invulnerable:0b}
execute if entity @a[tag=le.hhd] run rotate @s facing entity @p[tag=le.hhd] feet
execute rotated as @s run rotate @s ~ 0
function last_ember:lab/turn
scoreboard players operation #id le.l = @s le.lnk
function last_ember:lab/gen/cent_rear_up
execute at @s run function last_ember:lab/cent/rear_body_up
function last_ember:contract/k/cave_centipede/boxes_up
execute as @e[type=minecraft:item_display,tag=le.cs0] if score @s le.lnk = #id le.l run data modify entity @s item.components."minecraft:item_model" set value "last_ember:lab/cent_seg_belly"
execute as @e[type=minecraft:item_display,tag=le.cs1] if score @s le.lnk = #id le.l run data modify entity @s item.components."minecraft:item_model" set value "last_ember:lab/cent_seg_belly"
execute as @e[type=minecraft:item_display,tag=le.cs2] if score @s le.lnk = #id le.l run data modify entity @s item.components."minecraft:item_model" set value "last_ember:lab/cent_seg_belly"
function last_ember:lab/s/fish_taunt
