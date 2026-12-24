# T-047: as a player: 2 s of white; the line comes when the white is gone (the title covers the line over the hotbar)
title @s times 0 30 12
title @s title {"text":"\uE000","font":"last_ember:veil","color":"white","shadow_color":0}
execute at @s run playsound minecraft:entity.breeze.idle_ground ambient @s ~ ~ ~ 1 0.5
tag @s add le.isv
schedule function last_ember:isle/fog_line 36t append
