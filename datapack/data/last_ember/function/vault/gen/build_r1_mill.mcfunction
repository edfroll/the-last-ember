# the container of the treasury r1_mill with its loot table (the loot is made when a player opens it)
execute in minecraft:overworld run setblock -254 104 -298 minecraft:chest[facing=east]{LootTable:"last_ember:vault/r1_mill"} replace
scoreboard players set #b.r1_mill le.vt 1
