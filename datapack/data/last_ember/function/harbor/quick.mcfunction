# T-045: every 5 ticks while a living player is in Р2 (tag r2/quick)
execute if score #near le.hb matches 0 run return 0
execute as @a[scores={le.hbtrig=1..}] at @s run function last_ember:harbor/trig
execute if function last_ember:harbor/gen/anchor_near run function last_ember:harbor/gen/quick
