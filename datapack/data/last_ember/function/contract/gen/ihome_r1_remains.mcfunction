# generated: the item r1_remains at its home: shown while the contract is taken and it was not given yet (0) or when it came back (2: it can be taken)
scoreboard players set #want le.ct 0
execute if score #i_r1_remains le.ct matches 0 if score #r1_womb_s le.ct matches 2..4 run scoreboard players set #want le.ct 1
execute if score #i_r1_remains le.ct matches 2 run scoreboard players set #want le.ct 2
execute store result score #dn le.ct if entity @e[type=minecraft:item_display,tag=le.cid_r1_remains]
execute if score #want le.ct matches 1.. if score #dn le.ct matches 0 run summon minecraft:item_display -337.50 133.10 302.50 {Tags:["le.cid","le.cid_r1_remains"],item_display:"fixed",item:{id:"minecraft:rotten_flesh",count:1},billboard:"vertical",transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],scale:[0.45f,0.45f,0.45f],right_rotation:[0f,0f,0f,1f]}}
execute if score #want le.ct matches 0 run kill @e[type=minecraft:item_display,tag=le.cid_r1_remains]
execute if score #dn le.ct matches 2.. run kill @e[type=minecraft:item_display,tag=le.cid_r1_remains,limit=1]
execute store result score #dn le.ct if entity @e[type=minecraft:interaction,tag=le.cip_r1_remains]
execute if score #want le.ct matches 2 if score #dn le.ct matches 0 run summon minecraft:interaction -337.50 132.70 302.50 {Tags:["le.cipick","le.cip_r1_remains"],width:0.8f,height:0.8f,response:1b}
execute unless score #want le.ct matches 2 run kill @e[type=minecraft:interaction,tag=le.cip_r1_remains]
execute if score #dn le.ct matches 2.. run kill @e[type=minecraft:interaction,tag=le.cip_r1_remains,limit=1]
