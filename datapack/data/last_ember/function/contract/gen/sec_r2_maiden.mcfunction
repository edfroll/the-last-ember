# generated: every second while r2_maiden is taken (state 2..4)
execute if score #r2_maiden_g le.ct matches 1.. run scoreboard players remove #r2_maiden_g le.ct 1
scoreboard players operation @e[tag=le.ct_r2_maiden,tag=le.cmain,tag=!le.cmgs] le.cmg = #r2_maiden_mg le.ct
tag @e[tag=le.ct_r2_maiden,tag=le.cmain,tag=!le.cmgs] add le.cmgs
execute as @e[tag=le.ct_r2_maiden,tag=le.cmain] unless score @s le.cmg = #r2_maiden_mg le.ct run function last_ember:contract/m/vanish
execute if score #r2_maiden_s le.ct matches 3 if score #r2_maiden_m le.ct matches 0 if score #r2_maiden_w le.ct matches 0 unless score #peace le.ct matches 1 in minecraft:overworld positioned -944 51 -213 if score #online le.ct matches 2.. if predicate last_ember:night if entity @a[gamemode=!spectator,gamemode=!creative,distance=..48] run function last_ember:contract/gen/warn_start_r2_maiden
execute if score #r2_maiden_w le.ct matches 1.. run function last_ember:contract/gen/warn_r2_maiden
scoreboard players set #r2_maiden_sb le.ct 0
execute if score #r2_maiden_m le.ct matches 1 run scoreboard players add #r2_maiden_gn le.ct 1
execute if score #r2_maiden_m le.ct matches 1 as @e[tag=le.ct_r2_maiden,tag=le.cmain,limit=1] at @s run function last_ember:contract/gen/alive_r2_maiden
execute if score #r2_maiden_m le.ct matches 1 if score #r2_maiden_gn le.ct matches 1.. run function last_ember:contract/gen/gone_r2_maiden
