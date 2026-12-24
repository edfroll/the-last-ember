# T-048: every 5 ticks while a living player is in Р2 (tag r2/quick): a spider wakes when a living player comes within 8
execute if score #near le.tu matches 1 as @e[type=minecraft:cave_spider,tag=le.tsp] at @s if entity @e[type=minecraft:player,gamemode=!creative,gamemode=!spectator,distance=..8] if data entity @s {NoAI:1b} run function last_ember:tunnel/wake
