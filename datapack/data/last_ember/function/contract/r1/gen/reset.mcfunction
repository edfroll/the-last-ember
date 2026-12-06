# generated (tests / admin): Ivar gone, the house of the miller barred again, the hiding place full again
execute as @e[type=minecraft:villager,tag=le.civar] run function last_ember:contract/r1/gone
kill @e[type=minecraft:interaction,tag=le.cr1i]
kill @e[type=minecraft:villager,tag=le.cured_r1_wolf]
scoreboard players set #ivar le.ct 0
scoreboard players set #house le.ct 0
scoreboard players set #cachen le.ct 0
tag @a remove le.civgot
scoreboard players reset @a le.civwin
setblock 100 79 -490 minecraft:dark_oak_door[facing=west,half=upper,hinge=left,open=false,powered=false]
setblock 100 78 -490 minecraft:dark_oak_door[facing=west,half=lower,hinge=left,open=false,powered=false]
fill 101 78 -490 101 79 -490 minecraft:spruce_planks
