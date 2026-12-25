# generated (tools/build/hunt_dp.py): one more try: a random direction more than 75 degrees off his look
execute if score #tries le.hun matches ..0 run return 0
scoreboard players remove #tries le.hun 1
execute store result storage last_ember:contracts br.a int 1 run random value 75..285
execute store result storage last_ember:contracts br.d double 0.1 run random value 72..118
scoreboard players set #near le.hun 0
function last_ember:contract/m/near_dir with storage last_ember:contracts br
execute if score #near le.hun matches 1 run return 1
return run function last_ember:contract/m/near_try
