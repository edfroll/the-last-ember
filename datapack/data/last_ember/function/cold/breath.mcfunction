# T-057: as a player from the stage 1 up, every 3 seconds: his breath; the row of snowflakes, unless another line is younger than 3 seconds
scoreboard players set @s le.cfl 3
execute anchored eyes positioned ^ ^-0.15 ^0.35 run particle minecraft:white_smoke ~ ~ ~ 0.04 0.02 0.04 0.004 5 normal
execute if score @s le.line matches 1.. run return run scoreboard players set @s le.cfl 1
execute if score @s le.cold matches ..959 run return run title @s actionbar [{"text":"❄","color":"aqua"},{"text":"❄❄❄❄","color":"dark_gray"}]
execute if score @s le.cold matches ..1439 run return run title @s actionbar [{"text":"❄❄","color":"aqua"},{"text":"❄❄❄","color":"dark_gray"}]
execute if score @s le.cold matches ..1919 run return run title @s actionbar [{"text":"❄❄❄","color":"aqua"},{"text":"❄❄","color":"dark_gray"}]
execute if score @s le.cold matches ..2399 run return run title @s actionbar [{"text":"❄❄❄❄","color":"aqua"},{"text":"❄","color":"dark_gray"}]
title @s actionbar {"text":"❄❄❄❄❄","color":"white"}
