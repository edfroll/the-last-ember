# generated (tools/build/hunt_dp.py): the front of its body lies on the floor before it, its boxes too
scoreboard players operation #id le.l = @s le.lnk
execute at @s rotated ~ 0 positioned ^ ^ ^0.4 as @e[type=minecraft:item_display,tag=le.cs0] if score @s le.lnk = #id le.l run tp @s ~ ~ ~ ~ 8
execute at @s rotated ~ 0 positioned ^ ^ ^0.4 run tp @e[type=minecraft:interaction,tag=le.hbox,tag=le.cb0,limit=1] ~ ~ ~
execute at @s rotated ~ 0 positioned ^ ^ ^-0.7 as @e[type=minecraft:item_display,tag=le.cs1] if score @s le.lnk = #id le.l run tp @s ~ ~ ~ ~ 0
execute at @s rotated ~ 0 positioned ^ ^ ^-0.7 run tp @e[type=minecraft:interaction,tag=le.hbox,tag=le.cb1,limit=1] ~ ~ ~
execute at @s rotated ~ 0 positioned ^ ^ ^-1.8 as @e[type=minecraft:item_display,tag=le.cs2] if score @s le.lnk = #id le.l run tp @s ~ ~ ~ ~ 0
execute at @s rotated ~ 0 positioned ^ ^ ^-1.8 run tp @e[type=minecraft:interaction,tag=le.hbox,tag=le.cb2,limit=1] ~ ~ ~
execute at @s rotated ~ 0 positioned ^ ^ ^-2.9 as @e[type=minecraft:item_display,tag=le.cs3] if score @s le.lnk = #id le.l run tp @s ~ ~ ~ ~ 0
execute at @s rotated ~ 0 positioned ^ ^ ^-2.9 run tp @e[type=minecraft:interaction,tag=le.hbox,tag=le.cb3,limit=1] ~ ~ ~
execute if score #c_box le.hun matches 1 run function last_ember:contract/k/cave_centipede/boxes_back
