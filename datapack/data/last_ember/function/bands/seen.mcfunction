# T-036: as/at a player within 16 of the resting sentry: 1 when the sentry sees him: sneaking only within 10; within 60 degrees of the
# sentry's facing; the line from the sentry's eyes to the player's is free (#last_ember:gaze_pass)
execute if predicate last_ember:sneaking unless entity @e[tag=le.bnd_r1,tag=le.bd_sentry,tag=le.bdr,distance=..10] run return 0
execute at @e[tag=le.bnd_r1,tag=le.bd_sentry,tag=le.bdr,limit=1] run summon minecraft:marker ~ ~ ~ {Tags:["le.bdaim"]}
execute at @e[tag=le.bnd_r1,tag=le.bd_sentry,tag=le.bdr,limit=1] facing entity @s feet run tp @e[type=minecraft:marker,tag=le.bdaim,limit=1] ~ ~ ~ ~ 0
execute store result score #a le.bd run data get entity @e[type=minecraft:marker,tag=le.bdaim,limit=1] Rotation[0]
execute store result score #b le.bd run data get entity @e[tag=le.bnd_r1,tag=le.bd_sentry,tag=le.bdr,limit=1] Rotation[0]
kill @e[type=minecraft:marker,tag=le.bdaim]
scoreboard players operation #a le.bd -= #b le.bd
execute if score #a le.bd matches 181.. run scoreboard players remove #a le.bd 360
execute if score #a le.bd matches ..-181 run scoreboard players add #a le.bd 360
execute unless score #a le.bd matches -60..60 run return 0
scoreboard players set #rs le.bd 0
execute at @e[tag=le.bnd_r1,tag=le.bd_sentry,tag=le.bdr,limit=1] positioned ~ ~1.6 ~ facing entity @s eyes run return run function last_ember:bands/ray
