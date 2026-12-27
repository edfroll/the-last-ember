# generated: r1_wolf back to the start (the monster is removed; the participants lose their marks)
execute as @e[tag=le.ct_r1_wolf] run function last_ember:contract/m/vanish
execute as @e[tag=le.ct_r1_wolf_sm] run function last_ember:contract/m/vanish
kill @e[tag=le.brood_r1_wolf]
kill @e[type=minecraft:marker,tag=le.ctrail_r1_wolf]
scoreboard players set #r1_wolf_s le.ct 0
scoreboard players set #r1_wolf_m le.ct 0
scoreboard players set #r1_wolf_w le.ct 0
scoreboard players set #r1_wolf_oa le.ct 0
scoreboard players set #r1_wolf_ob le.ct 0
scoreboard players set #r1_wolf_da le.ct 0
scoreboard players set #r1_wolf_db le.ct 0
scoreboard players set #r1_wolf_hf le.ct 0
scoreboard players set #r1_wolf_rs le.ct 0
scoreboard players set #r1_wolf_rt le.ct 0
scoreboard players set #r1_wolf_wk le.ct 0
scoreboard players set #r1_wolf_g le.ct 0
scoreboard players set #r1_wolf_cu le.ct 0
scoreboard players set #r1_wolf_wt le.ct 0
scoreboard players set #r1_wolf_dr le.ct 0
scoreboard players set #r1_wolf_sb le.ct 0
scoreboard players set #r1_wolf_gn le.ct 0
scoreboard players set #r1_wolf_cl le.ct 1
scoreboard players set #r1_wolf_ca le.ct 1
scoreboard players set #r1_wolf_cb le.ct 1
tag @a remove le.cp_r1_wolf
tag @a remove le.cr_r1_wolf
tag @a remove le.drag_r1_wolf
data modify storage last_ember:contracts c.r1_wolf set value {s:0,n:0,got:0,parts:[],title:"Вой у мельницы"}
function last_ember:contract/gen/set_r1_wolf
function last_ember:contract/gen/ireset_r1_ring
