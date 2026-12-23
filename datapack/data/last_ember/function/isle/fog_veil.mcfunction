# T-047: as a player: 2 s of white, the line
title @s times 0 30 12
title @s title {"text":"\uE000","font":"last_ember:veil","color":"white","shadow_color":0}
title @s actionbar {"text":"Туман сомкнулся. Ему нужна вода, которая лечит.","color":"gray","italic":true}
execute at @s run playsound minecraft:entity.breeze.idle_ground ambient @s ~ ~ ~ 1 0.5
