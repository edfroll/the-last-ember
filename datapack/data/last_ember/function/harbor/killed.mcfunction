# T-045: advancement reward: a player killed one of the four (his body is still there): dead for ever, also when one blow was enough
advancement revoke @s only last_ember:harbor/killed
execute as @e[type=minecraft:drowned,tag=le.hba,nbt={Health:0f}] run function last_ember:harbor/killed_one
