# generated: the decoration entities of the lair b (summoned when missing, extra copies trimmed)
execute store result score #dn le.ct if entity @e[type=minecraft:item_display,tag=le.cdeco_b0]
execute if score #dn le.ct matches 0 run summon minecraft:item_display -340.50 135.05 300.50 {Tags:["le.cdeco","le.cdeco_b0"],Rotation:[35f,0f],item_display:"fixed",item:{id:"minecraft:wooden_shovel",count:1},transformation:{translation:[0f,0f,0f],left_rotation:[0.7071f,0.0000f,0.0000f,0.7071f],scale:[0.9f,0.9f,0.9f],right_rotation:[0f,0f,0f,1f]}}
execute if score #dn le.ct matches 2.. run kill @e[type=minecraft:item_display,tag=le.cdeco_b0,limit=1]
