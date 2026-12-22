# as a player who left the lake (or was hurt in it): the regeneration of the bath ends; a stronger one (a potion, an apple) is not ours
scoreboard players set @s le.hlr 0
execute if predicate last_ember:holy/bath_regen run effect clear @s minecraft:regeneration
