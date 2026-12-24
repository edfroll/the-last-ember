# generated: as a player who takes part in the fight of r2_maiden
execute if entity @s[tag=le.cp_r2_maiden] run return 0
tag @s add le.cp_r2_maiden
data modify storage last_ember:contracts c.r2_maiden.parts append from entity @s UUID
execute store result storage last_ember:contracts c.r2_maiden.n int 1 run data get storage last_ember:contracts c.r2_maiden.parts
