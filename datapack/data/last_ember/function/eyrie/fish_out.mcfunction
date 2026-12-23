# T-044: macro x y z: the block is plain stone again, a silverfish in the cell beside it
execute if block ~ ~ ~ minecraft:infested_cobblestone run setblock ~ ~ ~ minecraft:cobblestone
execute if block ~ ~ ~ minecraft:infested_stone run setblock ~ ~ ~ minecraft:stone
$execute positioned ~$(x) ~$(y) ~$(z) run summon minecraft:silverfish ~0.5 ~0.1 ~0.5
$execute positioned ~$(x) ~$(y) ~$(z) run particle minecraft:poof ~0.5 ~0.4 ~0.5 0.2 0.2 0.2 0.02 6
playsound minecraft:block.stone.break block @a[distance=..16] ~ ~ ~ 1 0.8
scoreboard players remove #left le.ey 1
scoreboard players add #woken le.ey 1
