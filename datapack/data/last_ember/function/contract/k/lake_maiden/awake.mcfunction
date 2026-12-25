# generated (tools/build/hunt_dp.py): and she is gone from sight
scoreboard players set @s le.ls 2
scoreboard players set @s le.lt 0
scoreboard players set @s le.hut 0
data merge entity @s {Invulnerable:0b}
execute store result score @s le.lhp run data get entity @s Health
function last_ember:contract/k/lake_maiden/hide
