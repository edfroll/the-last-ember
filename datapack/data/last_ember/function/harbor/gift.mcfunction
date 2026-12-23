# T-045: as a player at the Fisher: 1 = the lighthouse burns and he got his potion now (once per player)
execute unless score #lit le.hb matches 1 run return fail
execute if score @s le.hbgift matches 1 run return fail
scoreboard players set @s le.hbgift 1
tellraw @s [{"text":"Рыбак: ","color":"gold"},{"text":"Вижу свет сквозь щели. Давно не видел. Держи.","color":"white"}]
execute at @s run function last_ember:give/loot {table:"last_ember:item/harbor_gift",need:1}
return 1
