# generated: r2_maiden is done (killed or the curse lifted)
scoreboard players set #r2_maiden_s le.ct 5
function last_ember:contract/gen/set_r2_maiden
execute as @a[tag=le.cp_r2_maiden] run tellraw @s [{"text": "Заказ выполнен: ", "color": "gold"}, {"text": "«Песня из тумана»", "color": "white"}, {"text": ". Награда ждёт у доски.", "color": "gray"}]
function last_ember:contract/gen/head_r2_maiden
function last_ember:contract/gen/igone_r2_ribbon
