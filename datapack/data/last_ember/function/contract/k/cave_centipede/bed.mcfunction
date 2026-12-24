# generated (tools/build/hunt_dp.py): (new, or back in its lair) under the floor, whole, all its parts with it
scoreboard players set @s le.hus 0
scoreboard players set @s le.hut 0
data merge entity @s {NoAI:1b,Invulnerable:1b}
effect give @s minecraft:invisibility infinite 0 true
execute in minecraft:overworld run tp @s -853.5 60.5 -235.5
function last_ember:lab/gen/cent_rear_back
scoreboard players operation #id le.l = @s le.lnk
execute at @s as @e[tag=le.cseg] if score @s le.lnk = #id le.l run tp @s ~ ~ ~ 0 0
execute at @s as @e[type=minecraft:interaction,tag=le.cbox] if score @s le.lnk = #id le.l run tp @s ~ ~ ~
execute at @s as @e[type=minecraft:marker,tag=le.cmark] if score @s le.lnk = #id le.l run tp @s ~ ~ ~
execute as @e[type=minecraft:marker,tag=le.cmark] if score @s le.lnk = #id le.l run data modify entity @s data.h set value []
function last_ember:lab/cent/step
kill @e[type=minecraft:marker,tag=le.hcp]
execute at @s run summon minecraft:marker ~ ~ ~ {Tags:["le.hcp"]}
execute store result score #c_rum le.hun run random value 80..140
scoreboard players set #c_amb le.hun 0
scoreboard players set #c_cool le.hun 0
scoreboard players set #c_has le.hun 0
scoreboard players set #c_sil le.hun 0
scoreboard players set #c_up le.hun 0
scoreboard players set #c_deaf le.hun 0
tag @a remove le.hhs
