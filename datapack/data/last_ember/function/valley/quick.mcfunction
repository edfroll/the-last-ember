# T-042: every 5 ticks while a living player is in Р2 (tag r2/quick): the buttons of the Keeper, the stretches of the rockfall
execute as @a[scores={le.ktrig=1..}] at @s run function last_ember:valley/trig
execute if score #path_off le.tr matches 1 run return 0
function last_ember:valley/gen/rock_in
