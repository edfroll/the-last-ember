# generated (tools/build/hunt_dp.py): Liv at her place (#liv 1 the shore, 2 the valley), the current generation
execute if score #liv le.ct matches 1 run summon minecraft:mannequin -935.5 53 -191.5 {Tags:["le.npc","le.keep","le.noelite","le.livnpc","le.livnew"],profile:{texture:"last_ember:entity/liv"},CustomName:{text:"Лив",color:"gold"},CustomNameVisible:1b,hide_description:1b,immovable:1b,Invulnerable:1b,Silent:1b,PersistenceRequired:1b,Rotation:[20.0f,0f]}
execute if score #liv le.ct matches 1 run summon minecraft:interaction -935.5 53 -191.5 {Tags:["le.cr2i","le.livnpc","le.livnew"],width:0.9f,height:2.0f,response:1b}
execute if score #liv le.ct matches 2 run summon minecraft:mannequin -911.5 81 -61.5 {Tags:["le.npc","le.keep","le.noelite","le.livnpc","le.livnew"],profile:{texture:"last_ember:entity/liv"},CustomName:{text:"Лив",color:"gold"},CustomNameVisible:1b,hide_description:1b,immovable:1b,Invulnerable:1b,Silent:1b,PersistenceRequired:1b,Rotation:[45.0f,0f]}
execute if score #liv le.ct matches 2 run summon minecraft:interaction -911.5 81 -61.5 {Tags:["le.cr2i","le.livnpc","le.livnew"],width:0.9f,height:2.0f,response:1b}
scoreboard players operation @e[tag=le.livnew] le.liv = #livg le.ct
tag @e[tag=le.livnew] remove le.livnew
scoreboard players set #livm le.ct 0
