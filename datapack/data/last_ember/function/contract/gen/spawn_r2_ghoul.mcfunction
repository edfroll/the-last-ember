# generated: the monster of r2_ghoul at this place (lair: it waits dormant; others: it appears)
scoreboard players set #r2_ghoul_m le.ct 1
scoreboard players set #r2_ghoul_w le.ct 0
scoreboard players set #r2_ghoul_hf le.ct 0
scoreboard players set #r2_ghoul_gn le.ct 0
scoreboard players add #r2_ghoul_mg le.ct 1
function last_ember:contract/k/harbor_ghoul/spawn {id:"r2_ghoul",n:4,hp:160,max:660,hpm:652,dmg:8,arm:6}
scoreboard players operation @e[tag=le.ct_r2_ghoul,tag=le.cmain,tag=!le.cmgs] le.cmg = #r2_ghoul_mg le.ct
tag @e[tag=le.ct_r2_ghoul,tag=le.cmain,tag=!le.cmgs] add le.cmgs
execute if score #r2_ghoul_s le.ct matches 3 run function last_ember:contract/gen/fight_r2_ghoul
execute as @e[tag=le.ct_r2_ghoul,tag=le.cmain,limit=1] at @s run rotate @s facing entity @p[gamemode=!spectator] feet
