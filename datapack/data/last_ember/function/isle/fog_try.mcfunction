# T-047: as/at a living player in the shut mist: somebody within 64 carries the water of the font or the Drop, the Drop lies on the Chalice
# already, or chapter II is over: the mist opens for ever; else back to the Harbor
execute if score #fog le.is matches 1 run return 0
scoreboard players set #q le.is 0
execute if score #chapters le.alt matches 2.. run return run function last_ember:isle/fog_open
execute store result score #q le.is run data get storage last_ember:keys k.drop_source.st
execute if score #q le.is matches 1.. run return run function last_ember:isle/fog_open
execute as @a[gamemode=!spectator,distance=..64] if function last_ember:isle/fog_water run scoreboard players set #q le.is 1
execute if score #q le.is matches 1.. run return run function last_ember:isle/fog_open
function last_ember:isle/fog_back
