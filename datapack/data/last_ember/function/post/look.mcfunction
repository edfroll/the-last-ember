# T-056: as/at a mannequin
execute if entity @a[gamemode=!spectator,distance=..6] run tag @s add le.pturn
execute if entity @s[tag=!le.pturn] run return 0
execute unless entity @a[gamemode=!spectator,distance=..6] run return run function last_ember:post/gen/turn_back
rotate @s facing entity @p[gamemode=!spectator,distance=..6] eyes
