# T-043: every 5 ticks while a living player is in Р2 (tag r2/quick): the resting elites wake, a vial falls into the lake, the drowned keep off
execute if score #cv le.bw matches 1.. as @e[type=#last_ember:black_water_elites,tag=le.bwrest] at @s if entity @a[distance=..8,gamemode=!spectator,gamemode=!creative] run function last_ember:black_water/wake
execute if score #lk le.bw matches 1.. run function last_ember:black_water/gen/lake_quick
