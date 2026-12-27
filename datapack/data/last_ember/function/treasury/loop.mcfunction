# T-034: every 5 ticks: an owner asleep wakes when a player alive comes into its lair (only with the lair loaded and a player within 64)
# T-053: a region at a time: #r1t le.tr = a player is in Р1 outside the Refuge or in lair a under it (treasury/second), #r2 le.reg = in Р2 (region/r2_second)
# nobody in either: it stands (#tlr 0) until treasury/second starts it again
execute if score #r1t le.tr matches 0 if score #r2 le.reg matches 0 run return run scoreboard players set #tlr le.tr 0
scoreboard players set #tlr le.tr 1
schedule function last_ember:treasury/loop 5t replace
execute if score #r1t le.tr matches 1 run function last_ember:treasury/loop_r1
execute if score #r2 le.reg matches 1 run function last_ember:treasury/loop_r2
