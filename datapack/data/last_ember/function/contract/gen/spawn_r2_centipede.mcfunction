# generated: the monster of r2_centipede at this place (lair: it waits dormant; others: it appears)
scoreboard players set #r2_centipede_m le.ct 1
scoreboard players set #r2_centipede_w le.ct 0
scoreboard players set #r2_centipede_hf le.ct 0
scoreboard players set #r2_centipede_gn le.ct 0
scoreboard players add #r2_centipede_mg le.ct 1
function last_ember:contract/k/cave_centipede/spawn {id:"r2_centipede",n:5,hp:160,max:660,hpm:652,dmg:8,arm:6}
scoreboard players operation @e[tag=le.ct_r2_centipede,tag=le.cmain,tag=!le.cmgs] le.cmg = #r2_centipede_mg le.ct
tag @e[tag=le.ct_r2_centipede,tag=le.cmain,tag=!le.cmgs] add le.cmgs
execute as @e[tag=le.ct_r2_centipede,tag=le.cmain,limit=1] run scoreboard players set @s le.ls 0
execute as @e[tag=le.ct_r2_centipede,tag=le.cmain,limit=1] at @s run rotate @s facing entity @p[gamemode=!spectator] feet
