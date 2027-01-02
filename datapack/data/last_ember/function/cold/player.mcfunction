# T-057: as a living player at his place, once a second: what the cold does with him now
execute unless score @s le.cold matches 0..2400 run scoreboard players set @s le.cold 0
execute unless score @s le.coldt matches 0.. run scoreboard players operation @s le.coldt = #now le.cold
scoreboard players operation #d le.cold = #now le.cold
scoreboard players operation #d le.cold -= @s le.coldt
execute unless score #d le.cold matches 0..400 run function last_ember:cold/clear
scoreboard players operation @s le.coldt = #now le.cold
# warmth is above everything else
execute if function last_ember:cold/warm run return run function last_ember:cold/heat
tag @s remove le.ceased
execute if items entity @s armor.chest *[minecraft:custom_data~{le_nocold:1b}] run return run function last_ember:cold/state
execute if score @s le.hot > #now le.cold run return run function last_ember:cold/state
function last_ember:cold/add
function last_ember:cold/state
