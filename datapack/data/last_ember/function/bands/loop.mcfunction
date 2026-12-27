# T-036: every 5 ticks: the band's wake checks / leash (a player within 96 of its camp), the hatch of the mill (a player within 64);
# every 4th time the rest (bands/second), which also asks who is near (T-053: #n96, #nm le.bd)
execute if score #n96 le.bd matches 0 if score #nm le.bd matches 0 run return run function last_ember:bands/far
schedule function last_ember:bands/loop 5t replace
scoreboard players add #lc le.bd 1
execute if score #lc le.bd matches 4.. run function last_ember:bands/second
execute if score #n96 le.bd matches 1 in minecraft:overworld run function last_ember:bands/gen/near
execute if score #nm le.bd matches 1 in minecraft:overworld run function last_ember:bands/gen/hatch
