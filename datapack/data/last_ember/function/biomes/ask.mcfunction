# T-055: as a player: his cell from where he is
execute store result score #x le.bio run data get entity @s Pos[0]
execute store result score #z le.bio run data get entity @s Pos[2]
scoreboard players add #x le.bio 8192
scoreboard players add #z le.bio 8192
scoreboard players operation #x le.bio /= #64 le.bio
scoreboard players operation #z le.bio /= #64 le.bio
function last_ember:biomes/near
