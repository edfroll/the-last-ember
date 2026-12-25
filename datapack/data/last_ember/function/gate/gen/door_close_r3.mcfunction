# generated: the shortcut door of r3: locked (TEST)
setblock -573 83 -890 minecraft:iron_chain[axis=y]
setblock -575 83 -890 minecraft:iron_chain[axis=y]
setblock -574 82 -890 minecraft:iron_chain[axis=y]
setblock -573 81 -890 minecraft:iron_chain[axis=y]
setblock -575 81 -890 minecraft:iron_chain[axis=y]
setblock -574 83 -887 minecraft:air
setblock -574 83 -884 minecraft:air
setblock -574 79 -889 minecraft:dark_oak_door[facing=north,half=lower,hinge=left,open=false]
kill @e[type=minecraft:interaction,tag=le.scdoor,scores={le.scw=3}]
summon minecraft:interaction -573.5 79 -889.5 {Tags:["le.scdoor","le.scclick","le.scnew"],width:1.2f,height:2.2f,response:1b}
scoreboard players set @e[type=minecraft:interaction,tag=le.scnew] le.scw 3
tag @e[type=minecraft:interaction,tag=le.scnew] remove le.scnew
scoreboard players set #scvd_r3 le.gate 0
