# generated: every second while Ivar is cured
execute if score #house le.ct matches 1 if loaded 101 78 -490 unless block 101 78 -490 minecraft:air run function last_ember:contract/r1/gen/house_open
execute as @e[type=minecraft:villager,tag=le.civar] unless score @s le.civ = #ivg le.ct run function last_ember:contract/r1/gone
execute as @e[type=minecraft:interaction,tag=le.cr1i] unless score @s le.civ = #ivg le.ct run kill @s
execute if score #ivar le.ct matches 1 positioned 96 79 -490 unless entity @a[gamemode=!spectator,distance=..16] run return run function last_ember:contract/r1/gen/ivar_move
execute store result score #iv le.ct if entity @e[type=minecraft:villager,tag=le.civar]
execute if score #iv le.ct matches 2.. run kill @e[type=minecraft:villager,tag=le.civar,limit=1,sort=random]
execute if score #iv le.ct matches 1.. run return run scoreboard players set #ivm le.ct 0
execute if score #ivar le.ct matches 1 unless loaded 96 79 -490 run return 0
execute if score #ivar le.ct matches 2 unless loaded 103 78 -488 run return 0
scoreboard players add #ivm le.ct 1
execute if score #ivm le.ct matches 2.. run function last_ember:contract/r1/gen/ivar_again
