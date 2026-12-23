# T-045: as/at a player: a random place 13..31 from him at the surface of the bay, up to 20 tries
scoreboard players remove #try le.hb 1
execute store result storage last_ember:harbor r.a int 1 run random value 0..359
execute store result storage last_ember:harbor r.d int 1 run random value 13..31
execute store success score #q le.hb run function last_ember:harbor/try_at with storage last_ember:harbor r
kill @e[type=minecraft:marker,tag=le.hbspot]
execute if score #q le.hb matches 0 if score #try le.hb matches 1.. run function last_ember:harbor/try
