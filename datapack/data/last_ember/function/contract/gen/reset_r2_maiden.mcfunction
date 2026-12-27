# generated: r2_maiden back to the start (the monster is removed; the participants lose their marks)
execute as @e[tag=le.ct_r2_maiden] run function last_ember:contract/m/vanish
execute as @e[tag=le.ct_r2_maiden_sm] run function last_ember:contract/m/vanish
kill @e[tag=le.brood_r2_maiden]
kill @e[type=minecraft:marker,tag=le.ctrail_r2_maiden]
scoreboard players set #r2_maiden_s le.ct 0
scoreboard players set #r2_maiden_m le.ct 0
scoreboard players set #r2_maiden_w le.ct 0
scoreboard players set #r2_maiden_oa le.ct 0
scoreboard players set #r2_maiden_ob le.ct 0
scoreboard players set #r2_maiden_da le.ct 0
scoreboard players set #r2_maiden_db le.ct 0
scoreboard players set #r2_maiden_hf le.ct 0
scoreboard players set #r2_maiden_rs le.ct 0
scoreboard players set #r2_maiden_rt le.ct 0
scoreboard players set #r2_maiden_wk le.ct 0
scoreboard players set #r2_maiden_g le.ct 0
scoreboard players set #r2_maiden_cu le.ct 0
scoreboard players set #r2_maiden_wt le.ct 0
scoreboard players set #r2_maiden_dr le.ct 0
scoreboard players set #r2_maiden_sb le.ct 0
scoreboard players set #r2_maiden_gn le.ct 0
scoreboard players set #r2_maiden_cl le.ct 1
scoreboard players set #r2_maiden_ca le.ct 1
scoreboard players set #r2_maiden_cb le.ct 1
tag @a remove le.cp_r2_maiden
tag @a remove le.cr_r2_maiden
tag @a remove le.drag_r2_maiden
data modify storage last_ember:contracts c.r2_maiden set value {s:0,n:0,got:0,parts:[],title:"Песня из тумана"}
function last_ember:contract/gen/set_r2_maiden
function last_ember:contract/gen/ireset_r2_ribbon
