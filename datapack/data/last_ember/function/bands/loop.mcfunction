# T-036: every 5 ticks: the band's wake checks / leash (a player within 96 of its camp), the hatch of the mill (a player within 64);
# every 4th time the rest (bands/second)
schedule function last_ember:bands/loop 5t replace
scoreboard players add #lc le.bd 1
execute if score #lc le.bd matches 4.. run function last_ember:bands/second
execute if score #done le.bd matches 0 if score #routed le.bd matches 0 in minecraft:overworld run function last_ember:bands/gen/near
execute in minecraft:overworld if function last_ember:bands/gen/mill_near run function last_ember:bands/gen/hatch
