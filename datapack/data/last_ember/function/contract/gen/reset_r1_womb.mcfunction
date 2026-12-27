# generated: r1_womb back to the start (the monster is removed; the participants lose their marks)
execute as @e[tag=le.ct_r1_womb] run function last_ember:contract/m/vanish
execute as @e[tag=le.ct_r1_womb_sm] run function last_ember:contract/m/vanish
kill @e[tag=le.brood_r1_womb]
kill @e[type=minecraft:marker,tag=le.ctrail_r1_womb]
scoreboard players set #r1_womb_s le.ct 0
scoreboard players set #r1_womb_m le.ct 0
scoreboard players set #r1_womb_w le.ct 0
scoreboard players set #r1_womb_oa le.ct 0
scoreboard players set #r1_womb_ob le.ct 0
scoreboard players set #r1_womb_da le.ct 0
scoreboard players set #r1_womb_db le.ct 0
scoreboard players set #r1_womb_hf le.ct 0
scoreboard players set #r1_womb_rs le.ct 0
scoreboard players set #r1_womb_rt le.ct 0
scoreboard players set #r1_womb_wk le.ct 0
scoreboard players set #r1_womb_g le.ct 0
scoreboard players set #r1_womb_cu le.ct 0
scoreboard players set #r1_womb_wt le.ct 0
scoreboard players set #r1_womb_dr le.ct 0
scoreboard players set #r1_womb_sb le.ct 0
scoreboard players set #r1_womb_gn le.ct 0
scoreboard players set #r1_womb_cl le.ct 1
scoreboard players set #r1_womb_ca le.ct 1
scoreboard players set #r1_womb_cb le.ct 1
tag @a remove le.cp_r1_womb
tag @a remove le.cr_r1_womb
tag @a remove le.drag_r1_womb
data modify storage last_ember:contracts c.r1_womb set value {s:0,n:0,got:0,parts:[],title:"Тварь из протоки"}
function last_ember:contract/gen/set_r1_womb
function last_ember:contract/gen/ireset_r1_remains
