# T-057: as a player: a higher stage than a second ago
execute if score #s le.cold matches 1 run title @s actionbar {"text":"Пальцы не слушаются.","color":"aqua"}
execute if score #s le.cold matches 2 run title @s actionbar {"text":"Ноги тяжелеют.","color":"aqua"}
execute if score #s le.cold matches 3 run title @s actionbar {"text":"Хочется сесть.","color":"aqua"}
scoreboard players set @s le.line 4
scoreboard players set @s le.cfl 1
scoreboard players set @s le.cdm 0
playsound minecraft:block.powder_snow.step player @s ~ ~ ~ 1 0.7
