# T-049: advancement reward: a player hurt a band member: the band wakes
advancement revoke @s only last_ember:ebb/hit
execute if score #st le.eb matches 0 run function last_ember:ebb/wake_all
