# generated: r2_ghoul back to the start (the monster is removed; the participants lose their marks)
execute as @e[tag=le.ct_r2_ghoul] run function last_ember:contract/m/vanish
execute as @e[tag=le.ct_r2_ghoul_sm] run function last_ember:contract/m/vanish
kill @e[tag=le.brood_r2_ghoul]
kill @e[type=minecraft:marker,tag=le.ctrail_r2_ghoul]
scoreboard players set #r2_ghoul_s le.ct 0
scoreboard players set #r2_ghoul_m le.ct 0
scoreboard players set #r2_ghoul_w le.ct 0
scoreboard players set #r2_ghoul_oa le.ct 0
scoreboard players set #r2_ghoul_ob le.ct 0
scoreboard players set #r2_ghoul_da le.ct 0
scoreboard players set #r2_ghoul_db le.ct 0
scoreboard players set #r2_ghoul_hf le.ct 0
scoreboard players set #r2_ghoul_rs le.ct 0
scoreboard players set #r2_ghoul_rt le.ct 0
scoreboard players set #r2_ghoul_wk le.ct 0
scoreboard players set #r2_ghoul_g le.ct 0
scoreboard players set #r2_ghoul_cu le.ct 0
scoreboard players set #r2_ghoul_wt le.ct 0
scoreboard players set #r2_ghoul_dr le.ct 0
scoreboard players set #r2_ghoul_sb le.ct 0
scoreboard players set #r2_ghoul_gn le.ct 0
scoreboard players set #r2_ghoul_cl le.ct 1
scoreboard players set #r2_ghoul_ca le.ct 1
scoreboard players set #r2_ghoul_cb le.ct 1
tag @a remove le.cp_r2_ghoul
tag @a remove le.cr_r2_ghoul
tag @a remove le.drag_r2_ghoul
data modify storage last_ember:contracts c.r2_ghoul set value {s:0,n:0,got:0,parts:[],title:"Тот, кто под сваями"}
function last_ember:contract/gen/set_r2_ghoul
