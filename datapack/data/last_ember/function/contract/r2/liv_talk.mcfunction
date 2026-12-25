# generated (tools/build/hunt_dp.py): her windows: 1 the first time to who took part (with the gift, once), 2 later, 3 to a stranger
scoreboard players set @s le.livwin 3
execute unless entity @s[tag=le.cp_r2_maiden] run return run dialog show @s last_ember:contracts/liv_stranger
scoreboard players set @s le.livwin 2
execute if entity @s[tag=le.livgot] run return run dialog show @s last_ember:contracts/liv_again
scoreboard players set @s le.livwin 1
tag @s add le.livgot
execute at @s run function last_ember:give/loot {table:"last_ember:contract/cure_r2_maiden",need:3}
playsound minecraft:entity.item.pickup player @s ~ ~ ~ 0.8 1
dialog show @s last_ember:contracts/liv
