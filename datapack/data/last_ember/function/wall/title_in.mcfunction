# T-056: as/at him, every 5 ticks until the title
scoreboard players remove @s le.wlq 1
execute if score @s le.wlq matches 1.. run return run stopsound @s ambient
title @s times 10 80 20
title @s subtitle ""
title @s title {text:"Белая Тишь",color:"white"}
playsound minecraft:ambient.soul_sand_valley.mood ambient @s ~ ~ ~ 1 0.5 1
