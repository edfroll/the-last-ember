# as a sample: its Motion along the ground = the marker le.lvec (summoned at the sample plus the vector) minus the sample; the marker goes
# (T-040: the marker stood at the origin of the world before: with nobody at the Refuge that chunk is not loaded, no marker, no movement)
execute unless entity @e[type=minecraft:marker,tag=le.lvec] run return fail
execute store result score #a le.l run data get entity @s Pos[0] 1000
execute store result score #b le.l run data get entity @s Pos[2] 1000
execute store result score #mx le.l run data get entity @e[type=minecraft:marker,tag=le.lvec,limit=1] Pos[0] 1000
execute store result score #mz le.l run data get entity @e[type=minecraft:marker,tag=le.lvec,limit=1] Pos[2] 1000
scoreboard players operation #mx le.l -= #a le.l
scoreboard players operation #mz le.l -= #b le.l
execute store result entity @s Motion[0] double 0.001 run scoreboard players get #mx le.l
execute store result entity @s Motion[2] double 0.001 run scoreboard players get #mz le.l
kill @e[type=minecraft:marker,tag=le.lvec]
