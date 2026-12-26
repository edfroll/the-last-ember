# generated: the monster of r1_leshy at this place (lair: it waits dormant; others: it appears)
scoreboard players set #r1_leshy_m le.ct 1
scoreboard players set #r1_leshy_w le.ct 0
scoreboard players set #r1_leshy_hf le.ct 0
scoreboard players set #r1_leshy_gn le.ct 0
scoreboard players add #r1_leshy_mg le.ct 1
function last_ember:contract/k/grove_leshy/spawn {id:"r1_leshy",n:2,hp:120,max:620,hpm:612,dmg:6,arm:4}
scoreboard players operation @e[tag=le.ct_r1_leshy,tag=le.cmain,tag=!le.cmgs] le.cmg = #r1_leshy_mg le.ct
tag @e[tag=le.ct_r1_leshy,tag=le.cmain,tag=!le.cmgs] add le.cmgs
execute as @e[tag=le.ct_r1_leshy,tag=le.cmain,limit=1] run scoreboard players set @s le.ls 0
execute as @e[tag=le.ct_r1_leshy,tag=le.cmain,limit=1] at @s run rotate @s facing entity @p[gamemode=!spectator] feet
