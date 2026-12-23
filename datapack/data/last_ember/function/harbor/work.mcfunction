# T-045: every 5 ticks, as/at a player who works at a ring: further than 3 from it, or its chain is off already: broken off
scoreboard players operation #i le.hb = @s le.hbr
scoreboard players set #ok le.hb 0
execute as @e[type=minecraft:interaction,tag=le.hbring,distance=..3.4] if score @s le.hbi = #i le.hb run scoreboard players set #ok le.hb 1
execute if score #i le.hb matches 1 if score #c1 le.hb matches 0 run scoreboard players set #ok le.hb 0
execute if score #i le.hb matches 2 if score #c2 le.hb matches 0 run scoreboard players set #ok le.hb 0
execute if score #i le.hb matches 3 if score #c3 le.hb matches 0 run scoreboard players set #ok le.hb 0
execute if score #i le.hb matches 4 if score #c4 le.hb matches 0 run scoreboard players set #ok le.hb 0
execute if entity @s[gamemode=spectator] run scoreboard players set #ok le.hb 0
execute if score #ok le.hb matches 0 run title @s actionbar {"text":"Сорвалось.","color":"gray"}
execute if score #ok le.hb matches 0 run return run scoreboard players reset @s le.hbr
scoreboard players add @s le.hbw 5
execute if score @s le.hbw matches 5..14 run title @s actionbar [{"text":"■","color":"aqua"},{"text":"■■■■■","color":"dark_gray"}]
execute if score @s le.hbw matches 15..24 run title @s actionbar [{"text":"■■","color":"aqua"},{"text":"■■■■","color":"dark_gray"}]
execute if score @s le.hbw matches 25..34 run title @s actionbar [{"text":"■■■","color":"aqua"},{"text":"■■■","color":"dark_gray"}]
execute if score @s le.hbw matches 35..44 run title @s actionbar [{"text":"■■■■","color":"aqua"},{"text":"■■","color":"dark_gray"}]
execute if score @s le.hbw matches 45..54 run title @s actionbar [{"text":"■■■■■","color":"aqua"},{"text":"■","color":"dark_gray"}]
execute if score @s le.hbw matches 15 run playsound minecraft:block.chain.hit block @a[distance=..16] ~ ~ ~ 1.2 0.6
execute if score @s le.hbw matches 35 run playsound minecraft:block.chain.hit block @a[distance=..16] ~ ~ ~ 1.2 0.7
execute if score @s le.hbw matches 50 run playsound minecraft:block.chain.hit block @a[distance=..16] ~ ~ ~ 1.2 0.8
execute unless score @s le.hbw matches 60.. run return 0
scoreboard players reset @s le.hbr
execute if score #i le.hb matches 1 run return run function last_ember:harbor/gen/done_1
execute if score #i le.hb matches 2 run return run function last_ember:harbor/gen/done_2
execute if score #i le.hb matches 3 run return run function last_ember:harbor/gen/done_3
function last_ember:harbor/gen/done_4
