# generated: r2_centipede back to the start (the monster is removed; the participants lose their marks)
execute as @e[tag=le.ct_r2_centipede] run function last_ember:contract/m/vanish
execute as @e[tag=le.ct_r2_centipede_sm] run function last_ember:contract/m/vanish
kill @e[tag=le.brood_r2_centipede]
kill @e[type=minecraft:marker,tag=le.ctrail_r2_centipede]
function last_ember:contract/k/cave_centipede/wipe
scoreboard players set #r2_centipede_s le.ct 0
scoreboard players set #r2_centipede_m le.ct 0
scoreboard players set #r2_centipede_w le.ct 0
scoreboard players set #r2_centipede_oa le.ct 0
scoreboard players set #r2_centipede_ob le.ct 0
scoreboard players set #r2_centipede_da le.ct 0
scoreboard players set #r2_centipede_db le.ct 0
scoreboard players set #r2_centipede_hf le.ct 0
scoreboard players set #r2_centipede_rs le.ct 0
scoreboard players set #r2_centipede_rt le.ct 0
scoreboard players set #r2_centipede_wk le.ct 0
scoreboard players set #r2_centipede_g le.ct 0
scoreboard players set #r2_centipede_cu le.ct 0
scoreboard players set #r2_centipede_wt le.ct 0
scoreboard players set #r2_centipede_dr le.ct 0
scoreboard players set #r2_centipede_sb le.ct 0
scoreboard players set #r2_centipede_gn le.ct 0
scoreboard players set #r2_centipede_cl le.ct 1
scoreboard players set #r2_centipede_ca le.ct 1
scoreboard players set #r2_centipede_cb le.ct 1
tag @a remove le.cp_r2_centipede
tag @a remove le.cr_r2_centipede
tag @a remove le.drag_r2_centipede
data modify storage last_ember:contracts c.r2_centipede set value {s:0,n:0,got:0,parts:[],title:"Не топай"}
function last_ember:contract/gen/set_r2_centipede
