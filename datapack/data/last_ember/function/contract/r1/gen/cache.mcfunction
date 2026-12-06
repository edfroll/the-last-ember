# generated: the father's hiding place: once to every participant of r1_wolf, after the curse is lifted
execute unless score #r1_wolf_cu le.ct matches 1 run return 0
execute if entity @s[tag=le.civgot] run return run title @s actionbar {"text": "Под половицей пусто.", "color": "gray", "italic": false}
execute unless entity @s[tag=le.cp_r1_wolf] run return run title @s actionbar {"text": "Половица скрипит. Это не твоё.", "color": "gray", "italic": false}
tag @s add le.civgot
scoreboard players add #cachen le.ct 1
execute at @s run function last_ember:give/loot {table:"last_ember:contract/cure_r1_wolf",need:3}
title @s actionbar {"text": "Под половицей — отцовский тайник.", "color": "gold", "italic": false}
playsound minecraft:block.wood.break player @s ~ ~ ~ 0.8 1.3
