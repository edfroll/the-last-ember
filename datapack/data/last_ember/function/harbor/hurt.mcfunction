# T-045: advancement reward: a player hit one of the four: a sleeper wakes, he alone; one without a chain too
advancement revoke @s only last_ember:harbor/hurt
execute at @s as @e[type=minecraft:drowned,tag=le.hba,distance=..40,nbt={HurtTime:10s}] run function last_ember:harbor/hurt_one
