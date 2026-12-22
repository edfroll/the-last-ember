# generated: the shortcut door of r2: open (chains off, lanterns, the door open)
setblock -917 88 19 minecraft:air
setblock -919 88 19 minecraft:air
setblock -918 87 19 minecraft:air
setblock -917 86 19 minecraft:air
setblock -919 86 19 minecraft:air
setblock -918 88 22 minecraft:lantern[hanging=true]
setblock -918 88 25 minecraft:lantern[hanging=true]
setblock -918 84 20 minecraft:dark_oak_door[facing=north,half=lower,hinge=left,open=true]
kill @e[type=minecraft:interaction,tag=le.scdoor,scores={le.scw=2}]
scoreboard players set #scvd_r2 le.gate 1
