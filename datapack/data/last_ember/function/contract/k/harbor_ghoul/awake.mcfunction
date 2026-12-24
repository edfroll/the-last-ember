# generated (tools/build/hunt_dp.py): it lives
scoreboard players set @s le.ls 2
scoreboard players set @s le.lt 0
data merge entity @s {Invulnerable:0b}
execute store result score @s le.lhp run data get entity @s Health
function last_ember:contract/k/harbor_ghoul/to_water
