# generated (tools/build/hunt_dp.py): under the ground its body lies in one point under its head: it comes out of the hole after it
scoreboard players operation #id le.l = @s le.lnk
execute at @s as @e[type=minecraft:item_display,tag=le.cseg] if score @s le.lnk = #id le.l run tp @s ~ ~ ~ 0 0
execute at @s as @e[type=minecraft:interaction,tag=le.cbox] if score @s le.lnk = #id le.l run tp @s ~ ~ ~
execute at @s as @e[type=minecraft:marker,tag=le.cmark] if score @s le.lnk = #id le.l run tp @s ~ ~ ~
execute as @e[type=minecraft:marker,tag=le.cmark] if score @s le.lnk = #id le.l run data modify entity @s data.h set value []
