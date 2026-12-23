# T-043: advancement reward: a player hurt a resting elite of the caves: the one just hurt wakes
advancement revoke @s only last_ember:black_water/hit
execute as @e[type=#last_ember:black_water_elites,tag=le.bwrest,distance=..64] if data entity @s {HurtTime:10s} run function last_ember:black_water/wake
