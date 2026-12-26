# every second (castle/loop), in the overworld
scoreboard players set #t20 le.cas 0
execute if score #near le.cas matches 1 run return run function last_ember:castle/second
# T-053: nobody at the castle: only what does not need its chunks: the eyes fall asleep, the ambush gets ready again after 10 min, a volume carried
# away (one a second), the empty hall of a fight, the trophies of those who were away
execute store result score #gt le.cas run time query gametime
function last_ember:castle/eyes
execute if score #amb le.cas matches 1 run scoreboard players add #ambt le.cas 1
execute if score #amb le.cas matches 1 if score #ambt le.cas matches 600.. run scoreboard players set #amb le.cas 0
execute if score #king le.cs matches 2..5 run function last_ember:castle/kg/king_second
execute if score #king le.cs matches 6 as @a[tag=le.kpart] if score @s le.kfight = #fight le.cs run function last_ember:castle/kg/king_pay
scoreboard players add #vol le.cas 1
execute if score #vol le.cas matches 1 run function last_ember:castle/kg/vol_spring
execute if score #vol le.cas matches 2 run function last_ember:castle/kg/vol_summer
execute if score #vol le.cas matches 3 run function last_ember:castle/kg/vol_autumn
execute if score #vol le.cas matches 4 run function last_ember:castle/kg/vol_winter
execute if score #vol le.cas matches 5.. run function last_ember:castle/save
execute if score #vol le.cas matches 5.. run function last_ember:castle/kg/save
execute if score #vol le.cas matches 5.. run scoreboard players set #vol le.cas 0
