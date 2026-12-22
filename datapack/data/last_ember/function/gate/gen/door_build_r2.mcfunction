# generated: the shortcut door of r2 is placed (template, locked) once its chunk is loaded
place template last_ember:shortcut/door_r2 -914 83 28 180
kill @e[type=minecraft:interaction,tag=le.scdoor,scores={le.scw=2}]
summon minecraft:interaction -917.5 84 19.5 {Tags:["le.scdoor","le.scclick","le.scnew"],width:1.2f,height:2.2f,response:1b}
scoreboard players set @e[type=minecraft:interaction,tag=le.scnew] le.scw 2
tag @e[type=minecraft:interaction,tag=le.scnew] remove le.scnew
scoreboard players set #scb_r2 le.gate 1
scoreboard players set #scvd_r2 le.gate 0
