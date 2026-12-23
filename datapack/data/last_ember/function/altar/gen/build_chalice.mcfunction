# generated: the interactions and labels of the pedestals of chalice (as a function run in the dimension)
summon minecraft:interaction -965.5 109 -194.5 {width:1.1f,height:1.6f,response:1b,Tags:["le.ped","le.ped5"]}
execute positioned -965.5 109 -194.5 run scoreboard players set @e[type=minecraft:interaction,tag=le.ped5,distance=..1] le.pid 5
summon minecraft:text_display -965.5 110.95 -194.5 {billboard:"center",text:{"text":"Капля Истока","color":"dark_gray"},background:0,see_through:0b,Tags:["le.ped_lbl","le.ped_lbl5"],brightness:{sky:6,block:6}}
summon minecraft:interaction -965.5 109 -186.5 {width:1.1f,height:1.6f,response:1b,Tags:["le.ped","le.ped6"]}
execute positioned -965.5 109 -186.5 run scoreboard players set @e[type=minecraft:interaction,tag=le.ped6,distance=..1] le.pid 6
summon minecraft:text_display -965.5 110.95 -186.5 {billboard:"center",text:{"text":"Раковина Морских Богов","color":"dark_gray"},background:0,see_through:0b,Tags:["le.ped_lbl","le.ped_lbl6"],brightness:{sky:6,block:6}}
summon minecraft:interaction -949.5 109 -194.5 {width:1.1f,height:1.6f,response:1b,Tags:["le.ped","le.ped7"]}
execute positioned -949.5 109 -194.5 run scoreboard players set @e[type=minecraft:interaction,tag=le.ped7,distance=..1] le.pid 7
summon minecraft:text_display -949.5 110.95 -194.5 {billboard:"center",text:{"text":"Камень Чёрной Воды","color":"dark_gray"},background:0,see_through:0b,Tags:["le.ped_lbl","le.ped_lbl7"],brightness:{sky:6,block:6}}
summon minecraft:interaction -949.5 109 -186.5 {width:1.1f,height:1.6f,response:1b,Tags:["le.ped","le.ped8"]}
execute positioned -949.5 109 -186.5 run scoreboard players set @e[type=minecraft:interaction,tag=le.ped8,distance=..1] le.pid 8
summon minecraft:text_display -949.5 110.95 -186.5 {billboard:"center",text:{"text":"Якорь Утопленников","color":"dark_gray"},background:0,see_through:0b,Tags:["le.ped_lbl","le.ped_lbl8"],brightness:{sky:6,block:6}}
data modify storage last_ember:altars a.chalice.built set value 1b
