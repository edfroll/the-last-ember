# generated: the shortcut door of r3: open (chains off, lanterns, the door open)
setblock -573 83 -890 minecraft:air
setblock -575 83 -890 minecraft:air
setblock -574 82 -890 minecraft:air
setblock -573 81 -890 minecraft:air
setblock -575 81 -890 minecraft:air
setblock -574 83 -887 minecraft:lantern[hanging=true]
setblock -574 83 -884 minecraft:lantern[hanging=true]
setblock -574 79 -889 minecraft:dark_oak_door[facing=north,half=lower,hinge=left,open=true]
kill @e[type=minecraft:interaction,tag=le.scdoor,scores={le.scw=3}]
scoreboard players set #scvd_r3 le.gate 1
