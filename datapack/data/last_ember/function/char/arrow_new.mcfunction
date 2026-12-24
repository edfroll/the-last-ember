tag @s add le.ar
scoreboard players set #rg le.e 0
scoreboard players set #el le.e 0
scoreboard players set #ee le.e 0
execute on origin if entity @s[type=minecraft:player,tag=le.class.ranger] run scoreboard players operation #tier le.e = @s le.tier
execute on origin if entity @s[type=minecraft:player,tag=le.class.ranger] run scoreboard players set #rg le.e 1
execute on origin if entity @s[type=minecraft:player,tag=le.race.elf] run scoreboard players set #el le.e 1
execute if score #rg le.e matches 1 run function last_ember:char/arrow_fast
execute if score #el le.e matches 1 run function last_ember:char/arrow_strong
execute on origin if entity @s[tag=le.elite] run scoreboard players set #ee le.e 1
execute if score #ee le.e matches 1 run function last_ember:char/arrow_elite
# T-049: a harpooner of the band of the Ebb
execute on origin if entity @s[tag=le.eb_m] run scoreboard players set #ee le.e 2
execute if score #ee le.e matches 2 run function last_ember:ebb/arrow
# T-049: an arrow of the Widow of the Storm: 5 of damage at its speed 1.6
execute on origin if entity @s[tag=le.tr_widow] run scoreboard players set #ee le.e 3
execute if score #ee le.e matches 3 run data modify entity @s damage set value 3.1d
