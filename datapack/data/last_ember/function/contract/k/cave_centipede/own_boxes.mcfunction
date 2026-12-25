# generated (tools/build/hunt_dp.py): le.hbody = every part of its body that is no passenger (wipe); its hit boxes are asked only after a punch (lab/cent/boxes); those of the samples every tick, as before (lab/tick)
scoreboard players operation #id le.l = @s le.lnk
execute as @e[type=minecraft:interaction,tag=le.cbox] if score @s le.lnk = #id le.l run tag @s add le.hbox
execute as @e[type=minecraft:interaction,tag=le.hbox] run tag @s add le.hbody
execute as @e[type=minecraft:item_display,tag=le.cseg] if score @s le.lnk = #id le.l run tag @s add le.hbody
execute as @e[type=minecraft:marker,tag=le.cmark] if score @s le.lnk = #id le.l run tag @s add le.hbody
