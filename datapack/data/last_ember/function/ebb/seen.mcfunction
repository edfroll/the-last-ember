# T-049: as/at a player within 16 of the resting sentry: 1 when the sentry sees him: sneaking only within 10; within 60 degrees of the
# sentry's facing; the line from the sentry's eyes to the player's is free (#last_ember:gaze_pass)
execute if predicate last_ember:sneaking unless entity @e[tag=le.eb_m,tag=le.eb_sentry,tag=le.ebr,distance=..10] run return 0
execute at @e[tag=le.eb_m,tag=le.eb_sentry,tag=le.ebr,limit=1] run summon minecraft:marker ~ ~ ~ {Tags:["le.ebaim"]}
execute at @e[tag=le.eb_m,tag=le.eb_sentry,tag=le.ebr,limit=1] facing entity @s feet run tp @e[type=minecraft:marker,tag=le.ebaim,limit=1] ~ ~ ~ ~ 0
execute store result score #a le.eb run data get entity @e[type=minecraft:marker,tag=le.ebaim,limit=1] Rotation[0]
execute store result score #b le.eb run data get entity @e[tag=le.eb_m,tag=le.eb_sentry,tag=le.ebr,limit=1] Rotation[0]
kill @e[type=minecraft:marker,tag=le.ebaim]
scoreboard players operation #a le.eb -= #b le.eb
execute if score #a le.eb matches 181.. run scoreboard players remove #a le.eb 360
execute if score #a le.eb matches ..-181 run scoreboard players add #a le.eb 360
execute unless score #a le.eb matches -60..60 run return 0
scoreboard players set #rs le.eb 0
execute at @e[tag=le.eb_m,tag=le.eb_sentry,tag=le.ebr,limit=1] positioned ~ ~1.6 ~ facing entity @s eyes run return run function last_ember:ebb/ray
