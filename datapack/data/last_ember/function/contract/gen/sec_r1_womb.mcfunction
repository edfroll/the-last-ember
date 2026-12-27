# generated: every second while r1_womb is taken (state 2..4)
execute if score #r1_womb_g le.ct matches 1.. run scoreboard players remove #r1_womb_g le.ct 1
scoreboard players operation @e[tag=le.ct_r1_womb,tag=le.cmain,tag=!le.cmgs] le.cmg = #r1_womb_mg le.ct
tag @e[tag=le.ct_r1_womb,tag=le.cmain,tag=!le.cmgs] add le.cmgs
execute as @e[tag=le.ct_r1_womb,tag=le.cmain] unless score @s le.cmg = #r1_womb_mg le.ct run function last_ember:contract/m/vanish
execute if score #r1_womb_s le.ct matches 3 if score #r1_womb_m le.ct matches 0 if score #r1_womb_w le.ct matches 0 unless score #peace le.ct matches 1 in minecraft:overworld positioned -346 131 315 if score #online le.ct matches 2.. if score #r1_womb_sb le.ct matches 1 if entity @a[gamemode=!spectator,gamemode=!creative,distance=..48] run function last_ember:contract/gen/warn_start_r1_womb
execute if score #r1_womb_w le.ct matches 1.. run function last_ember:contract/gen/warn_r1_womb
scoreboard players set #r1_womb_sb le.ct 0
execute if score #r1_womb_m le.ct matches 1 run scoreboard players add #r1_womb_gn le.ct 1
execute if score #r1_womb_m le.ct matches 1 as @e[tag=le.ct_r1_womb,tag=le.cmain,limit=1] at @s run function last_ember:contract/gen/alive_r1_womb
execute if score #r1_womb_m le.ct matches 1 if score #r1_womb_gn le.ct matches 1.. run function last_ember:contract/gen/gone_r1_womb
