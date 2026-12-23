# T-044: at an infested block: the free cell it opens into
execute if block ~1 ~ ~ #minecraft:air run return run function last_ember:eyrie/fish_out {x:1,y:0,z:0}
execute if block ~-1 ~ ~ #minecraft:air run return run function last_ember:eyrie/fish_out {x:-1,y:0,z:0}
execute if block ~ ~ ~1 #minecraft:air run return run function last_ember:eyrie/fish_out {x:0,y:0,z:1}
execute if block ~ ~ ~-1 #minecraft:air run return run function last_ember:eyrie/fish_out {x:0,y:0,z:-1}
execute if block ~ ~-1 ~ #minecraft:air run return run function last_ember:eyrie/fish_out {x:0,y:-1,z:0}
