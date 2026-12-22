# T-042: every 5 ticks while a living player is in Р2 (region/r2_second starts the chain)
scoreboard players operation #r2q le.reg = #r2 le.reg
execute if score #r2 le.reg matches 0 run return 0
schedule function last_ember:region/r2_quick 5t replace
execute in minecraft:overworld run function #last_ember:r2/quick
