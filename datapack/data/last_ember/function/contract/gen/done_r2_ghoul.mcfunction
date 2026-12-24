# generated: r2_ghoul is done (killed or the curse lifted)
scoreboard players set #r2_ghoul_s le.ct 5
function last_ember:contract/gen/set_r2_ghoul
execute as @a[tag=le.cp_r2_ghoul] run tellraw @s [{"text": "Заказ выполнен: ", "color": "gold"}, {"text": "«Тот, кто под сваями»", "color": "white"}, {"text": ". Награда ждёт у доски.", "color": "gray"}]
function last_ember:contract/gen/head_r2_ghoul
