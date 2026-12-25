# generated (tools/build/hunt_dp.py): as a player: 1 = a light in one of his hands, or he carries the Ember with its Light
execute if items entity @s weapon.* #last_ember:hand_light run return 1
execute if entity @s[tag=le.carrier] if score #chapters le.alt matches 1.. run return 1
return 0
