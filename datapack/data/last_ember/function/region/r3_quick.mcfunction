# T-054: every 5 ticks while a living player is in Р3 (region/r3_second starts the chain)
scoreboard players operation #r3q le.reg = #r3 le.reg
execute if score #r3 le.reg matches 0 run return 0
schedule function last_ember:region/r3_quick 5t replace
execute in minecraft:overworld run function #last_ember:r3/quick
