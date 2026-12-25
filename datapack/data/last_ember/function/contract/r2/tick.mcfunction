# generated (tools/build/hunt_dp.py): as the monster of a contract of R2, every second tick (#t2 le.ct = 0; lab/tick, contract/m/tick): all steps and clocks count two (the NBT and the commands of a monster are the load of the server; the clients draw the way between)
execute if score @s le.ls matches 3 run return run function last_ember:lab/dying
scoreboard players operation #t10 le.ct = #gt le.l
scoreboard players operation #t10 le.ct %= #10 le.ct
execute if entity @s[tag=le.hghoul] run return run function last_ember:contract/gen/mt_r2_ghoul
execute if entity @s[tag=le.hmaid] run return run function last_ember:contract/gen/mt_r2_maiden
function last_ember:contract/gen/mt_r2_centipede
