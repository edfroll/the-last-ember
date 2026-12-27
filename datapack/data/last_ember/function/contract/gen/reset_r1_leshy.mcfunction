# generated: r1_leshy back to the start (the monster is removed; the participants lose their marks)
execute as @e[tag=le.ct_r1_leshy] run function last_ember:contract/m/vanish
execute as @e[tag=le.ct_r1_leshy_sm] run function last_ember:contract/m/vanish
kill @e[tag=le.brood_r1_leshy]
kill @e[type=minecraft:marker,tag=le.ctrail_r1_leshy]
scoreboard players set #r1_leshy_s le.ct 0
scoreboard players set #r1_leshy_m le.ct 0
scoreboard players set #r1_leshy_w le.ct 0
scoreboard players set #r1_leshy_oa le.ct 0
scoreboard players set #r1_leshy_ob le.ct 0
scoreboard players set #r1_leshy_da le.ct 0
scoreboard players set #r1_leshy_db le.ct 0
scoreboard players set #r1_leshy_hf le.ct 0
scoreboard players set #r1_leshy_rs le.ct 0
scoreboard players set #r1_leshy_rt le.ct 0
scoreboard players set #r1_leshy_wk le.ct 0
scoreboard players set #r1_leshy_g le.ct 0
scoreboard players set #r1_leshy_cu le.ct 0
scoreboard players set #r1_leshy_wt le.ct 0
scoreboard players set #r1_leshy_dr le.ct 0
scoreboard players set #r1_leshy_sb le.ct 0
scoreboard players set #r1_leshy_gn le.ct 0
scoreboard players set #r1_leshy_cl le.ct 1
scoreboard players set #r1_leshy_ca le.ct 1
scoreboard players set #r1_leshy_cb le.ct 1
tag @a remove le.cp_r1_leshy
tag @a remove le.cr_r1_leshy
tag @a remove le.drag_r1_leshy
data modify storage last_ember:contracts c.r1_leshy set value {s:0,n:0,got:0,parts:[],title:"Дерево, что ходит"}
function last_ember:contract/gen/set_r1_leshy
