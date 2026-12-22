# generated: the shortcut door of r2: locked (TEST)
setblock -917 88 19 minecraft:iron_chain[axis=y]
setblock -919 88 19 minecraft:iron_chain[axis=y]
setblock -918 87 19 minecraft:iron_chain[axis=y]
setblock -917 86 19 minecraft:iron_chain[axis=y]
setblock -919 86 19 minecraft:iron_chain[axis=y]
setblock -918 88 22 minecraft:air
setblock -918 88 25 minecraft:air
setblock -918 84 20 minecraft:dark_oak_door[facing=north,half=lower,hinge=left,open=false]
kill @e[type=minecraft:interaction,tag=le.scdoor,scores={le.scw=2}]
summon minecraft:interaction -917.5 84 19.5 {Tags:["le.scdoor","le.scclick","le.scnew"],width:1.2f,height:2.2f,response:1b}
scoreboard players set @e[type=minecraft:interaction,tag=le.scnew] le.scw 2
tag @e[type=minecraft:interaction,tag=le.scnew] remove le.scnew
scoreboard players set #scvd_r2 le.gate 0
