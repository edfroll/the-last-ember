# generated: r1_leshy is taken (by the take button or the admin)
scoreboard players set #r1_leshy_s le.ct 2
function last_ember:contract/gen/set_r1_leshy
tellraw @a[gamemode=!spectator,gamemode=!creative] [{"text": "Заказ взят: ", "color": "gold"},{"text": "«Дерево, что ходит»", "color": "white"},{"text": ". Присядьте у места, где всё случилось, — увидите следы.", "color": "gray"}]
execute as @a[gamemode=!spectator,gamemode=!creative] at @s run playsound minecraft:item.book.page_turn player @s ~ ~ ~ 1 0.8
