# generated: the monster of r2_maiden at this place (lair: it waits dormant; others: it appears)
scoreboard players set #r2_maiden_m le.ct 1
scoreboard players set #r2_maiden_w le.ct 0
scoreboard players set #r2_maiden_hf le.ct 0
scoreboard players set #r2_maiden_gn le.ct 0
scoreboard players add #r2_maiden_mg le.ct 1
function last_ember:contract/k/lake_maiden/spawn {id:"r2_maiden",n:6,hp:160,max:660,hpm:652,dmg:8,arm:6}
scoreboard players operation @e[tag=le.ct_r2_maiden,tag=le.cmain,tag=!le.cmgs] le.cmg = #r2_maiden_mg le.ct
tag @e[tag=le.ct_r2_maiden,tag=le.cmain,tag=!le.cmgs] add le.cmgs
execute if score #r2_maiden_s le.ct matches 3 run function last_ember:contract/gen/fight_r2_maiden
execute as @e[tag=le.ct_r2_maiden,tag=le.cmain,limit=1] at @s run rotate @s facing entity @p[gamemode=!spectator] feet
