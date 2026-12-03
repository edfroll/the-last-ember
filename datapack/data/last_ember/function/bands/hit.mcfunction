# T-036: advancement reward: a player hurt a band member: the band wakes
advancement revoke @s only last_ember:bands/hit
execute if score #st le.bd matches 0 run function last_ember:bands/wake_all
