# generated: the shortcut door of r3 is placed (template, locked) once its chunk is loaded
place template last_ember:shortcut/door_r3 -570 78 -881 180
kill @e[type=minecraft:interaction,tag=le.scdoor,scores={le.scw=3}]
summon minecraft:interaction -573.5 79 -889.5 {Tags:["le.scdoor","le.scclick","le.scnew"],width:1.2f,height:2.2f,response:1b}
scoreboard players set @e[type=minecraft:interaction,tag=le.scnew] le.scw 3
tag @e[type=minecraft:interaction,tag=le.scnew] remove le.scnew
scoreboard players set #scb_r3 le.gate 1
scoreboard players set #scvd_r3 le.gate 0
