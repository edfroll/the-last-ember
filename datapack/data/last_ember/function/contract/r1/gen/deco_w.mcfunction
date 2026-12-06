# generated: the decoration entities of the lair w (summoned when missing, extra copies trimmed)
execute store result score #dn le.ct if entity @e[type=minecraft:item_display,tag=le.cdeco_w0]
execute if score #dn le.ct matches 0 run summon minecraft:item_display 118.30 75.07 -483.40 {Tags:["le.cdeco","le.cdeco_w0"],Rotation:[30f,0f],item_display:"fixed",item:{id:"minecraft:bone",count:1},transformation:{translation:[0f,0f,0f],left_rotation:[0.7071f,0.0000f,0.0000f,0.7071f],scale:[0.55f,0.55f,0.55f],right_rotation:[0f,0f,0f,1f]}}
execute if score #dn le.ct matches 2.. run kill @e[type=minecraft:item_display,tag=le.cdeco_w0,limit=1]
execute store result score #dn le.ct if entity @e[type=minecraft:item_display,tag=le.cdeco_w1]
execute if score #dn le.ct matches 0 run summon minecraft:item_display 117.40 75.07 -481.50 {Tags:["le.cdeco","le.cdeco_w1"],Rotation:[-70f,0f],item_display:"fixed",item:{id:"minecraft:bone",count:1},transformation:{translation:[0f,0f,0f],left_rotation:[0.7071f,0.0000f,0.0000f,0.7071f],scale:[0.55f,0.55f,0.55f],right_rotation:[0f,0f,0f,1f]}}
execute if score #dn le.ct matches 2.. run kill @e[type=minecraft:item_display,tag=le.cdeco_w1,limit=1]
execute store result score #dn le.ct if entity @e[type=minecraft:item_display,tag=le.cdeco_w2]
execute if score #dn le.ct matches 0 run summon minecraft:item_display 118.50 75.10 -481.70 {Tags:["le.cdeco","le.cdeco_w2"],Rotation:[110f,0f],item_display:"fixed",item:{id:"minecraft:bread",count:1},transformation:{translation:[0f,0f,0f],left_rotation:[0.7071f,0.0000f,0.0000f,0.7071f],scale:[0.55f,0.55f,0.55f],right_rotation:[0f,0f,0f,1f]}}
execute if score #dn le.ct matches 2.. run kill @e[type=minecraft:item_display,tag=le.cdeco_w2,limit=1]
execute store result score #dn le.ct if entity @e[type=minecraft:item_display,tag=le.cdeco_w3]
execute if score #dn le.ct matches 0 run summon minecraft:item_display 118.60 75.10 -482.40 {Tags:["le.cdeco","le.cdeco_w3"],Rotation:[200f,0f],item_display:"fixed",item:{id:"minecraft:skeleton_skull",count:1},transformation:{translation:[0f,0f,0f],left_rotation:[0.0000f,0.0000f,0.0000f,1.0000f],scale:[0.45f,0.45f,0.45f],right_rotation:[0f,0f,0f,1f]}}
execute if score #dn le.ct matches 2.. run kill @e[type=minecraft:item_display,tag=le.cdeco_w3,limit=1]
