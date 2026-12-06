# generated: r1_womb is done (killed or the curse lifted)
scoreboard players set #r1_womb_s le.ct 5
function last_ember:contract/gen/set_r1_womb
execute as @a[tag=le.cp_r1_womb] run tellraw @s [{"text": "Заказ выполнен: ", "color": "gold"}, {"text": "«Тварь из протоки»", "color": "white"}, {"text": ". Награда ждёт у доски.", "color": "gray"}]
function last_ember:contract/gen/head_r1_womb
function last_ember:contract/gen/igone_r1_remains
