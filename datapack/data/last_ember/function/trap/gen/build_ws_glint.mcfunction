# generated: build ws_glint
scoreboard players set #ws_glint_bl le.tr 1
execute in minecraft:overworld unless entity @e[type=minecraft:interaction,tag=le.ft,scores={le.tid=26}] run summon minecraft:interaction -923.5 117 -483.5 {width:0.8f,height:0.8f,response:1b,Tags:["le.ft","le.ftnew"]}
execute in minecraft:overworld run scoreboard players set @e[type=minecraft:interaction,tag=le.ftnew,limit=1] le.tid 26
execute in minecraft:overworld as @e[tag=le.ftnew] run tag @s remove le.ftnew
execute in minecraft:overworld unless entity @e[type=minecraft:item_display,tag=le.ftd,scores={le.tid=26}] run summon minecraft:item_display -923.5 117.5 -483.5 {Tags:["le.ftd","le.ftnew"],billboard:"vertical",brightness:{sky:15,block:15},item:{id:"minecraft:gold_nugget",count:1},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.45f,0.45f,0.45f]}}
execute in minecraft:overworld run scoreboard players set @e[type=minecraft:item_display,tag=le.ftnew,limit=1] le.tid 26
execute in minecraft:overworld as @e[tag=le.ftnew] run tag @s remove le.ftnew
