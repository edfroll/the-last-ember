# the container of the treasury r2_carrack with its loot table (the loot is made when a player opens it)
execute in minecraft:overworld run setblock -1349 45 -259 minecraft:chest[facing=east]{LootTable:"last_ember:vault/r2_carrack"} replace
scoreboard players set #b.r2_carrack le.vt 1
