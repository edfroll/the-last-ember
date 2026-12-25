# generated: r2_centipede is done (killed or the curse lifted)
scoreboard players set #r2_centipede_s le.ct 5
function last_ember:contract/gen/set_r2_centipede
execute as @a[tag=le.cp_r2_centipede] run tellraw @s [{"text": "Заказ выполнен: ", "color": "gold"}, {"text": "«Не топай»", "color": "white"}, {"text": ". Награда ждёт у доски.", "color": "gray"}]
function last_ember:contract/gen/head_r2_centipede
