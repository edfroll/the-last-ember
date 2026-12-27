# generated: the monster of r1_wolf at this place (lair: it waits dormant; others: it appears)
scoreboard players set #r1_wolf_m le.ct 1
scoreboard players set #r1_wolf_w le.ct 0
scoreboard players set #r1_wolf_hf le.ct 0
scoreboard players set #r1_wolf_gn le.ct 0
scoreboard players add #r1_wolf_mg le.ct 1
function last_ember:contract/k/heath_wolf/spawn {id:"r1_wolf",n:1,hp:120,max:620,hpm:612,dmg:6,arm:4}
scoreboard players operation @e[tag=le.ct_r1_wolf,tag=le.cmain,tag=!le.cmgs] le.cmg = #r1_wolf_mg le.ct
tag @e[tag=le.ct_r1_wolf,tag=le.cmain,tag=!le.cmgs] add le.cmgs
execute if score #r1_wolf_s le.ct matches 3 run function last_ember:contract/gen/fight_r1_wolf
execute as @e[tag=le.ct_r1_wolf,tag=le.cmain,limit=1] at @s run rotate @s facing entity @p[gamemode=!spectator] feet
