# T-047: every second: the water before the pier is kept loaded for 10 s after a return
scoreboard players add #ff le.is 1
execute if score #ff le.is matches 12.. run function last_ember:isle/gen/unforce
