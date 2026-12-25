# generated: as the player who pressed the take button of r2_maiden
execute unless score #r2_maiden_s le.ct matches 1 run return 0
execute unless entity @e[type=minecraft:interaction,tag=le.cb_r0,distance=..10] run return 0
execute if score #online le.ct matches ..1 run return run tellraw @s {"text": "Этот заказ — на двоих. Возвращайтесь вдвоём.", "color": "gold"}
function last_ember:contract/gen/give_r2_maiden
