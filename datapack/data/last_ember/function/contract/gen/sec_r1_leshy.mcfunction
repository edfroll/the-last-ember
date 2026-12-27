# generated: every second while r1_leshy is taken (state 2..4)
execute if score #r1_leshy_g le.ct matches 1.. run scoreboard players remove #r1_leshy_g le.ct 1
scoreboard players operation @e[tag=le.ct_r1_leshy,tag=le.cmain,tag=!le.cmgs] le.cmg = #r1_leshy_mg le.ct
tag @e[tag=le.ct_r1_leshy,tag=le.cmain,tag=!le.cmgs] add le.cmgs
execute as @e[tag=le.ct_r1_leshy,tag=le.cmain] unless score @s le.cmg = #r1_leshy_mg le.ct run function last_ember:contract/m/vanish
execute if score #r1_leshy_s le.ct matches 2..3 if score #r1_leshy_m le.ct matches 0 unless score #peace le.ct matches 1 in minecraft:overworld if score #online le.ct matches 2.. if loaded -296 89 -16 unless entity @a[distance=..16] positioned -296 89 -16 run function last_ember:contract/gen/spawn_r1_leshy
execute if score #r1_leshy_m le.ct matches 1 run scoreboard players add #r1_leshy_gn le.ct 1
execute if score #r1_leshy_m le.ct matches 1 as @e[tag=le.ct_r1_leshy,tag=le.cmain,limit=1] at @s run function last_ember:contract/gen/alive_r1_leshy
execute if score #r1_leshy_m le.ct matches 1 if score #r1_leshy_gn le.ct matches 1.. run function last_ember:contract/gen/gone_r1_leshy
