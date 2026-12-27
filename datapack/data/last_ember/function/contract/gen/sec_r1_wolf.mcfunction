# generated: every second while r1_wolf is taken (state 2..4)
execute if score #r1_wolf_g le.ct matches 1.. run scoreboard players remove #r1_wolf_g le.ct 1
scoreboard players operation @e[tag=le.ct_r1_wolf,tag=le.cmain,tag=!le.cmgs] le.cmg = #r1_wolf_mg le.ct
tag @e[tag=le.ct_r1_wolf,tag=le.cmain,tag=!le.cmgs] add le.cmgs
execute as @e[tag=le.ct_r1_wolf,tag=le.cmain] unless score @s le.cmg = #r1_wolf_mg le.ct run function last_ember:contract/m/vanish
execute if score #r1_wolf_s le.ct matches 3 if score #r1_wolf_m le.ct matches 0 if score #r1_wolf_w le.ct matches 0 unless score #peace le.ct matches 1 in minecraft:overworld positioned 117 75 -483 if score #online le.ct matches 2.. if predicate last_ember:night if score #r1_wolf_sb le.ct matches 1 if entity @a[gamemode=!spectator,gamemode=!creative,distance=..48] run function last_ember:contract/gen/warn_start_r1_wolf
execute if score #r1_wolf_w le.ct matches 1.. run function last_ember:contract/gen/warn_r1_wolf
scoreboard players set #r1_wolf_sb le.ct 0
execute if score #r1_wolf_m le.ct matches 1 run scoreboard players add #r1_wolf_gn le.ct 1
execute if score #r1_wolf_m le.ct matches 1 as @e[tag=le.ct_r1_wolf,tag=le.cmain,limit=1] at @s run function last_ember:contract/gen/alive_r1_wolf
execute if score #r1_wolf_m le.ct matches 1 if score #r1_wolf_gn le.ct matches 1.. run function last_ember:contract/gen/gone_r1_wolf
