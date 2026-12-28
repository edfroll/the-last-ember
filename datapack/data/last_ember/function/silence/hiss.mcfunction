# T-057: every 2 seconds as a player within 5 of a patch of powder snow: a quiet hiss once in 6..10 seconds, for him alone
execute unless score @s le.silh matches 1..10 run scoreboard players set @s le.silh 2
scoreboard players remove @s le.silh 2
execute if score @s le.silh matches 1.. run return 0
playsound minecraft:block.fire.extinguish block @s ~ ~ ~ 0.12 1.7
execute store result score @s le.silh run random value 6..10
