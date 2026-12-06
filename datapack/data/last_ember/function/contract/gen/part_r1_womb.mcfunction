# generated: as a player who takes part in the fight of r1_womb
execute if entity @s[tag=le.cp_r1_womb] run return 0
tag @s add le.cp_r1_womb
data modify storage last_ember:contracts c.r1_womb.parts append from entity @s UUID
execute store result storage last_ember:contracts c.r1_womb.n int 1 run data get storage last_ember:contracts c.r1_womb.parts
