# generated: the health of the monster of r2_ghoul: after a blow of a player (#hunt_hit), else every second
scoreboard players set #hurt le.ct 0
execute store result score #h le.ct run data get entity @s Health 10
execute if score #h le.ct < @s le.chp run function last_ember:contract/gen/hurt_r2_ghoul
execute if score #hurt le.ct matches 1 run function last_ember:contract/k/harbor_ghoul/hurt
scoreboard players operation @s le.chp = #h le.ct
execute if score #hurt le.ct matches 1 run function last_ember:lab/pain
execute if score #h le.ct matches ..5000 run tag @s add le.hodd
execute if score #h le.ct matches ..5000 run function last_ember:lab/die
execute if score #h le.ct matches ..5000 run return 1
execute if score #r2_ghoul_hf le.ct matches 0 if score #h le.ct matches ..5800 run function last_ember:contract/gen/half_r2_ghoul
return 0
