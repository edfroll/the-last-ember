# as/at one player: his zones and traps now (zones/run with what is known of his cell)
execute if entity @s[tag=le.slot1] run return run function last_ember:zones/run with storage last_ember:zt s1
execute if entity @s[tag=le.slot2] run return run function last_ember:zones/run with storage last_ember:zt s2
execute if entity @s[tag=le.slot3] run return run function last_ember:zones/run with storage last_ember:zt s3
function last_ember:zones/run with storage last_ember:zt s0
