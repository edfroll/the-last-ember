# generated (tools/build/hunt_dp.py): she is seen
tag @s add le.hvis
effect clear @s minecraft:invisibility
item replace entity @s armor.head with minecraft:stick[minecraft:item_model="last_ember:lab/maiden_gown"]
item replace entity @s armor.chest with minecraft:stick[minecraft:equippable={slot:"chest",asset_id:"last_ember:hunt_maiden"}]
item replace entity @s armor.legs with minecraft:stick[minecraft:equippable={slot:"legs",asset_id:"last_ember:hunt_maiden"}]
tag @s add le.hhead
playsound last_ember:creature.water_hag.breath_fast hostile @a[distance=..32] ~ ~ ~ 1.4 1
particle minecraft:falling_water ~ ~1.2 ~ 0.4 0.7 0.4 0 20
