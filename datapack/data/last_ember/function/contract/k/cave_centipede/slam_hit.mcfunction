# generated (tools/build/hunt_dp.py): the body comes down on whom it hears
scoreboard players operation #id le.l = @s le.lnk
execute if entity @a[tag=le.hhd,distance=..8] run rotate @s facing entity @p[tag=le.hhd] feet
execute rotated as @s run rotate @s ~ 0
function last_ember:lab/turn
function last_ember:lab/gen/cent_rear_slam
execute at @s rotated ~ 0 positioned ^ ^ ^0.4 as @e[type=minecraft:item_display,tag=le.cs0] if score @s le.lnk = #id le.l run tp @s ~ ~ ~ ~ 8
execute at @s rotated ~ 0 positioned ^ ^ ^-0.7 as @e[type=minecraft:item_display,tag=le.cs1] if score @s le.lnk = #id le.l run tp @s ~ ~ ~ ~ 0
execute at @s rotated ~ 0 positioned ^ ^ ^-1.8 as @e[type=minecraft:item_display,tag=le.cs2] if score @s le.lnk = #id le.l run tp @s ~ ~ ~ ~ 0
execute at @s rotated ~ 0 positioned ^ ^ ^-2.9 as @e[type=minecraft:item_display,tag=le.cs3] if score @s le.lnk = #id le.l run tp @s ~ ~ ~ ~ 0
function last_ember:lab/cent/step
function last_ember:lab/s/fish_emerge
playsound last_ember:creature.scolopendromorph.combat_hit hostile @a[distance=..48] ~ ~ ~ 1.8 0.8
execute at @s rotated ~ 0 positioned ^ ^ ^1.8 run particle minecraft:block{block_state:"minecraft:coarse_dirt"} ~ ~0.2 ~ 1.0 0.3 1.0 0.25 50
tag @s add le.lme
execute at @s rotated ~ 0 positioned ^ ^ ^2.2 as @a[tag=le.hhd,distance=..2.6] at @s run function last_ember:contract/k/cave_centipede/slammed
tag @s remove le.lme
