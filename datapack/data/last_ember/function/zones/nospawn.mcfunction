# every 20 ticks: monsters out of the no_spawn zones around every player (creative players and spectators load chunks too)
scoreboard players set #t20 le.z 0
execute store result score #on le.z if entity @a
execute unless score #on le.z = #slotn le.z run function last_ember:zones/slots
scoreboard players set #nx le.z -1
execute as @a at @s run function last_ember:zones/nospawn_me
