# generated: Ivar at his place (#ivar 1 the circle, 2 the house) with the current generation
execute if score #ivar le.ct matches 1 run summon minecraft:villager 96.50 79.00 -489.50 {Tags:["le.npc","le.noelite","le.cured","le.cured_r1_wolf","le.civar","le.civnew"],NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,Silent:1b,CustomNameVisible:1b,Rotation:[90f,0f],CustomName:{"text": "Ивар, сын мельника", "color": "white", "italic": false},VillagerData:{level:1,profession:"minecraft:none",type:"minecraft:plains"}}
execute if score #ivar le.ct matches 1 run summon minecraft:interaction 96.50 79.00 -489.50 {Tags:["le.cr1i","le.civtalk","le.civnew"],width:0.9f,height:2.0f,response:1b}
execute if score #ivar le.ct matches 2 run summon minecraft:villager 103.50 78.00 -488.50 {Tags:["le.npc","le.noelite","le.cured","le.cured_r1_wolf","le.civar","le.civnew"],NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,Silent:1b,CustomNameVisible:1b,Rotation:[90f,0f],CustomName:{"text": "Ивар, сын мельника", "color": "white", "italic": false},VillagerData:{level:1,profession:"minecraft:none",type:"minecraft:plains"}}
execute if score #ivar le.ct matches 2 run summon minecraft:interaction 103.50 78.00 -488.50 {Tags:["le.cr1i","le.civtalk","le.civnew"],width:0.9f,height:2.0f,response:1b}
execute if score #ivar le.ct matches 2 run summon minecraft:interaction 104.50 78.00 -491.50 {Tags:["le.cr1i","le.civcache","le.civnew"],width:0.9f,height:0.3f,response:1b}
scoreboard players operation @e[tag=le.civnew] le.civ = #ivg le.ct
tag @e[tag=le.civnew] remove le.civnew
scoreboard players set #ivm le.ct 0
