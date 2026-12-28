# T-057 (advancement cold/hot): as a player who ate something hot (custom_data le_hot: the stew of the Black Post, T-056): -800 at once, 2 minutes without any cold
advancement revoke @s only last_ember:cold/hot
execute unless score @s le.cold matches 0..2400 run scoreboard players set @s le.cold 0
execute if score @s le.cst matches 2.. run function last_ember:cold/ease
scoreboard players remove @s le.cold 800
execute if score @s le.cold matches ..-1 run scoreboard players set @s le.cold 0
execute store result score @s le.hot run time query gametime
scoreboard players add @s le.hot 2400
playsound minecraft:block.campfire.crackle player @s ~ ~ ~ 1 1
