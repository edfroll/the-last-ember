# generated: as a player who takes part in the fight of r2_ghoul
execute if entity @s[tag=le.cp_r2_ghoul] run return 0
tag @s add le.cp_r2_ghoul
data modify storage last_ember:contracts c.r2_ghoul.parts append from entity @s UUID
execute store result storage last_ember:contracts c.r2_ghoul.n int 1 run data get storage last_ember:contracts c.r2_ghoul.parts
