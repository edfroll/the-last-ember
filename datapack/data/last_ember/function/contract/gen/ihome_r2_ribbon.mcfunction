# generated: the item r2_ribbon at its home: shown while the contract is taken and it was not given yet (0) or when it came back (2: it can be taken)
scoreboard players set #want le.ct 0
execute if score #i_r2_ribbon le.ct matches 0 if score #r2_maiden_s le.ct matches 2..4 run scoreboard players set #want le.ct 1
execute if score #i_r2_ribbon le.ct matches 2 run scoreboard players set #want le.ct 2
execute store result score #dn le.ct if entity @e[type=minecraft:item_display,tag=le.cid_r2_ribbon]
execute if score #want le.ct matches 1.. if score #dn le.ct matches 0 run summon minecraft:item_display -942.35 54.35 -193.0 {Tags:["le.cid","le.cid_r2_ribbon"],item_display:"fixed",item:{id:"minecraft:stick",count:1,components:{"minecraft:item_model":"last_ember:lab/ribbon"}},billboard:"vertical",transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],scale:[0.45f,0.45f,0.45f],right_rotation:[0f,0f,0f,1f]}}
execute if score #want le.ct matches 0 run kill @e[type=minecraft:item_display,tag=le.cid_r2_ribbon]
execute if score #dn le.ct matches 2.. run kill @e[type=minecraft:item_display,tag=le.cid_r2_ribbon,limit=1]
execute store result score #dn le.ct if entity @e[type=minecraft:interaction,tag=le.cip_r2_ribbon]
execute if score #want le.ct matches 2 if score #dn le.ct matches 0 run summon minecraft:interaction -942.35 53.95 -193.0 {Tags:["le.cipick","le.cip_r2_ribbon"],width:0.8f,height:0.8f,response:1b}
execute unless score #want le.ct matches 2 run kill @e[type=minecraft:interaction,tag=le.cip_r2_ribbon]
execute if score #dn le.ct matches 2.. run kill @e[type=minecraft:interaction,tag=le.cip_r2_ribbon,limit=1]
