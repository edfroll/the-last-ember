# generated: every second while r2_centipede is taken (state 2..4)
execute if score #r2_centipede_g le.ct matches 1.. run scoreboard players remove #r2_centipede_g le.ct 1
scoreboard players operation @e[tag=le.ct_r2_centipede,tag=le.cmain,tag=!le.cmgs] le.cmg = #r2_centipede_mg le.ct
tag @e[tag=le.ct_r2_centipede,tag=le.cmain,tag=!le.cmgs] add le.cmgs
execute as @e[tag=le.ct_r2_centipede,tag=le.cmain] unless score @s le.cmg = #r2_centipede_mg le.ct run function last_ember:contract/m/vanish
execute if score #r2_centipede_s le.ct matches 2..3 if score #r2_centipede_m le.ct matches 0 unless score #peace le.ct matches 1 in minecraft:overworld if score #online le.ct matches 2.. if loaded -854 62 -236 unless entity @a[distance=..16] positioned -854 62 -236 run function last_ember:contract/gen/spawn_r2_centipede
execute if score #r2_centipede_m le.ct matches 1 run scoreboard players add #r2_centipede_gn le.ct 1
execute if score #r2_centipede_m le.ct matches 1 as @e[tag=le.ct_r2_centipede,tag=le.cmain,limit=1] at @s run function last_ember:contract/gen/alive_r2_centipede
execute if score #r2_centipede_m le.ct matches 1 if score #r2_centipede_gn le.ct matches 1.. run function last_ember:contract/gen/gone_r2_centipede
