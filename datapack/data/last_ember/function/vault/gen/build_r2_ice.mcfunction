# the container of the treasury r2_ice with its loot table (the loot is made when a player opens it)
execute in minecraft:overworld run setblock -821 191 -184 minecraft:chest[facing=east]{LootTable:"last_ember:vault/r2_ice"} replace
scoreboard players set #b.r2_ice le.vt 1
