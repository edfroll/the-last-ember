# generated: r1_wolf is done (killed or the curse lifted)
scoreboard players set #r1_wolf_s le.ct 5
function last_ember:contract/gen/set_r1_wolf
execute as @a[tag=le.cp_r1_wolf] run tellraw @s [{"text": "Заказ выполнен: ", "color": "gold"}, {"text": "«Вой у мельницы»", "color": "white"}, {"text": ". Награда ждёт у доски.", "color": "gray"}]
function last_ember:contract/gen/head_r1_wolf
function last_ember:contract/gen/igone_r1_ring
