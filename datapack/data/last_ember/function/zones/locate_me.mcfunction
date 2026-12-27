# as/at a creative player or a spectator (zones/run does not ask him): the cell he is in -> his scores le.pcx, le.pcz
function last_ember:zones/locate
scoreboard players operation @s le.pcx = #x le.z
scoreboard players operation @s le.pcz = #zz le.z
# what is known of his cell for zones/run is forgotten: back in survival in the same cell he is asked anew (else his scores would stay those of the flight)
execute if entity @s[tag=le.slot1] run data modify storage last_ember:zt s1.v set value -60000000
execute if entity @s[tag=le.slot2] run data modify storage last_ember:zt s2.v set value -60000000
execute if entity @s[tag=le.slot3] run data modify storage last_ember:zt s3.v set value -60000000
