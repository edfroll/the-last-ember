# T-044: advancement reward: a player right-clicked the grate at the end of the mine: from the inside it opens for ever
advancement revoke @s only last_ember:eyrie/grate
execute if score #grate le.ey matches 1 run return 0
execute if function last_ember:eyrie/gen/grate_side run return run function last_ember:eyrie/gen/grate_open
title @s actionbar {"text":"Заперто с той стороны.","color":"gray"}
playsound minecraft:block.chain.hit block @a[distance=..12] ~ ~ ~ 0.8 0.7
