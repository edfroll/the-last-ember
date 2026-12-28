# T-057 (advancement cold/rime_hit): as a player struck by a dead man in rime armour (le.rime): +200 to the cold, where it is cold; not by the Warmth of the Ember,
# not after the hot stew, not in a cloak against the cold
advancement revoke @s only last_ember:cold/rime_hit
execute if score #cold_off le.reg matches 1 run return 0
execute if entity @s[tag=le.warm] run return 0
execute at @s unless biome ~ ~ ~ #last_ember:cold run return 0
execute at @s unless entity @s[x=-1600,y=-64,z=-1600,dx=3199,dy=2000,dz=729] run return 0
execute if items entity @s armor.chest *[minecraft:custom_data~{le_nocold:1b}] run return 0
execute store result score #now le.cold run time query gametime
execute if score @s le.hot > #now le.cold run return 0
execute unless score @s le.cold matches 0..2400 run scoreboard players set @s le.cold 0
scoreboard players add @s le.cold 200
execute if score @s le.cold matches 2401.. run scoreboard players set @s le.cold 2400
