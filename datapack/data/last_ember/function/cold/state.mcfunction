# T-057: as a player at his place, every second after the count: the stage and what it does (the effects are pulses of 2 s: in the warmth they end by themselves)
scoreboard players operation #max le.cold > @s le.cold
scoreboard players set #s le.cold 0
execute if score @s le.cold matches 1200.. run scoreboard players set #s le.cold 1
execute if score @s le.cold matches 1800.. run scoreboard players set #s le.cold 2
execute if score @s le.cold matches 2400.. run scoreboard players set #s le.cold 3
execute unless score @s le.cst matches 0..3 run scoreboard players set @s le.cst 0
execute if score #s le.cold > @s le.cst run function last_ember:cold/worse
scoreboard players operation @s le.cst = #s le.cold
execute if score #s le.cold matches 0 run return 0
scoreboard players remove @s le.cfl 1
execute unless score @s le.cfl matches 1.. run function last_ember:cold/breath
# by the warmth only the breath and the snowflakes are left
execute if score #h le.cold matches 1 run return 0
execute if score #s le.cold matches 1 run return 0
execute if score #s le.cold matches 2 run return run effect give @s minecraft:slowness 2 0 true
effect give @s minecraft:slowness 2 1 true
scoreboard players add @s le.cdm 1
execute if score @s le.cdm matches ..3 run return 0
scoreboard players set @s le.cdm 0
damage @s 2 minecraft:freeze
