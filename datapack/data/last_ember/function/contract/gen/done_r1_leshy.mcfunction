# generated: r1_leshy is done (killed or the curse lifted)
scoreboard players set #r1_leshy_s le.ct 5
function last_ember:contract/gen/set_r1_leshy
execute as @a[tag=le.cp_r1_leshy] run tellraw @s [{"text": "Заказ выполнен: ", "color": "gold"}, {"text": "«Дерево, что ходит»", "color": "white"}, {"text": ". Награда ждёт у доски.", "color": "gray"}]
function last_ember:contract/gen/head_r1_leshy
