# T-055: as/at a player of any game mode in the overworld: his cell of 64 x 64 -> biomes/near; le.pcx, le.pcz are kept every 5 ticks for survival and
# adventure only (zones/moved), a creative player, a spectator and a new one are asked where they are; not again when the player before was in the same
execute unless score @s le.pcx matches 0.. run return run function last_ember:biomes/ask
execute if entity @s[gamemode=creative] run return run function last_ember:biomes/ask
execute if entity @s[gamemode=spectator] run return run function last_ember:biomes/ask
scoreboard players operation #x le.bio = @s le.pcx
scoreboard players operation #z le.bio = @s le.pcz
function last_ember:biomes/near
