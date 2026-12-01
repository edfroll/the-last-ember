# T-035: every 5 ticks while an echo runs (lines, silhouettes, listeners who walked away)
scoreboard players set #run le.sw 0
function last_ember:swords/gen/ticks
execute if score #run le.sw matches 1 run schedule function last_ember:swords/tick 5t append
execute if score #run le.sw matches 0 run scoreboard players set #tk le.sw 0
