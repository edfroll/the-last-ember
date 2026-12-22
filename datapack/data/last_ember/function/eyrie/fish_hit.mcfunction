# T-044: advancement reward: a player hurt a silverfish: in the mine the stone round it wakes, at most once in 2 s for the whole mine
advancement revoke @s only last_ember:eyrie/fish
execute if score #fc le.ey > #gt le.e run return 0
execute at @s as @e[type=minecraft:silverfish,distance=..32,nbt={HurtTime:10s},sort=nearest,limit=1] if function last_ember:eyrie/gen/in_mine at @s align xyz run function last_ember:eyrie/fish_wake
