# generated (tools/build/hunt_dp.py): the rumble under the floor, growing before the first surfacing
execute if score #c_first le.hun matches 121.. run playsound last_ember:creature.scolopendromorph.combat_underground_mouvement hostile @a[distance=..64] ~ ~ ~ 1.0 0.7
execute if score #c_first le.hun matches 61..120 run playsound last_ember:creature.scolopendromorph.combat_underground_mouvement hostile @a[distance=..64] ~ ~ ~ 1.5 0.85
execute if score #c_first le.hun matches 1..60 run playsound last_ember:creature.scolopendromorph.combat_underground_mouvement hostile @a[distance=..64] ~ ~ ~ 2.2 1.0
execute if score #c_first le.hun matches 0 run playsound last_ember:creature.scolopendromorph.combat_underground_mouvement hostile @a[distance=..64] ~ ~ ~ 1.5 1
execute if score #c_first le.hun matches 1.. run function last_ember:contract/k/cave_centipede/quiver
