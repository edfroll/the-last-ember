# generated (tools/build/hunt_dp.py): as a monster of R2: 1 = it did not live for 5 s (all of them were gone at once, dead or by a door, and its chunk with them): it goes home whole, as when they walk away
execute unless score @s le.hug matches 0.. run scoreboard players operation @s le.hug = #gt le.l
scoreboard players operation #gap le.hun = #gt le.l
scoreboard players operation #gap le.hun -= @s le.hug
scoreboard players operation @s le.hug = #gt le.l
execute if score #gap le.hun matches 100.. run return 1
return 0
