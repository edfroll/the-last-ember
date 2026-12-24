# the container of the treasury r2_tide with its loot table (the loot is made when a player opens it)
execute in minecraft:overworld run setblock -1209 67 -151 minecraft:chest[facing=west]{LootTable:"last_ember:vault/r2_tide"} replace
scoreboard players set #b.r2_tide le.vt 1
