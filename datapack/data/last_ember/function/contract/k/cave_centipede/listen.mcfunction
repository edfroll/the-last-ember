# generated (tools/build/hunt_dp.py): nobody is heard: the head turns, the claws click
scoreboard players operation #x le.hun = @s le.hut
scoreboard players operation #x le.hun %= #30 le.hun
execute if score #x le.hun matches 0 store result score #r le.hun run random value 0..3
execute if score #x le.hun matches 0 if score #r le.hun matches 0 rotated as @s run rotate @s ~35 0
execute if score #x le.hun matches 0 if score #r le.hun matches 1 rotated as @s run rotate @s ~-35 0
execute if score #x le.hun matches 0 if score #r le.hun matches 2 rotated as @s run rotate @s ~18 0
execute if score #x le.hun matches 0 if score #r le.hun matches 3 rotated as @s run rotate @s ~-18 0
execute if score #x le.hun matches 14 run playsound last_ember:creature.scolopendromorph.combat_folded hostile @a[distance=..64] ~ ~ ~ 1.4 1.2
