# T-057: as a player by the warmth: -120 a second; the first second of it from the stage 2 up says so once
execute if score @s le.cst matches 2.. unless entity @s[tag=le.ceased] run function last_ember:cold/ease
scoreboard players remove @s le.cold 120
execute if score @s le.cold matches ..-1 run scoreboard players set @s le.cold 0
scoreboard players set #h le.cold 1
function last_ember:cold/state
scoreboard players set #h le.cold 0
