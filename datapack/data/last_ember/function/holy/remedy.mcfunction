# MODULE (as a player), macro ticks: poison, withering, the wounds rot and venom are gone and poison and withering do not take him for that many
# ticks (the mechanism of the antidote, T-010: a longer one that still runs is not shortened)
effect clear @s minecraft:poison
effect clear @s minecraft:wither
scoreboard players set @s le.wrot 0
scoreboard players set @s le.wven 0
scoreboard players operation #t le.hl = #gt le.e
$scoreboard players add #t le.hl $(ticks)
execute unless score @s le.immune >= #t le.hl run scoreboard players operation @s le.immune = #t le.hl
tag @s add le.immune
