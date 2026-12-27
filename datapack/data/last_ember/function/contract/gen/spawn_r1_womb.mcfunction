# generated: the monster of r1_womb at this place (lair: it waits dormant; others: it appears)
scoreboard players set #r1_womb_m le.ct 1
scoreboard players set #r1_womb_w le.ct 0
scoreboard players set #r1_womb_hf le.ct 0
scoreboard players set #r1_womb_gn le.ct 0
scoreboard players add #r1_womb_mg le.ct 1
function last_ember:contract/k/bog_womb/spawn {id:"r1_womb",n:3,hp:120,max:620,hpm:612,dmg:6,arm:4}
scoreboard players operation @e[tag=le.ct_r1_womb,tag=le.cmain,tag=!le.cmgs] le.cmg = #r1_womb_mg le.ct
tag @e[tag=le.ct_r1_womb,tag=le.cmain,tag=!le.cmgs] add le.cmgs
execute if score #r1_womb_s le.ct matches 3 run function last_ember:contract/gen/fight_r1_womb
execute as @e[tag=le.ct_r1_womb,tag=le.cmain,limit=1] at @s run rotate @s facing entity @p[gamemode=!spectator] feet
