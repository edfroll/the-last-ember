# generated: the decoration entities of the lair l (summoned when missing, extra copies trimmed)
execute store result score #dn le.ct if entity @e[type=minecraft:item_display,tag=le.cdeco_l0]
execute if score #dn le.ct matches 0 run summon minecraft:item_display -320.70 89.75 -16.50 {Tags:["le.cdeco","le.cdeco_l0"],Rotation:[90f,0f],item_display:"fixed",item:{id:"minecraft:iron_axe",count:1},transformation:{translation:[0f,0f,0f],left_rotation:[0.0000f,0.0000f,-0.3420f,0.9397f],scale:[0.8f,0.8f,0.8f],right_rotation:[0f,0f,0f,1f]}}
execute if score #dn le.ct matches 2.. run kill @e[type=minecraft:item_display,tag=le.cdeco_l0,limit=1]
