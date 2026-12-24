# generated (tools/build/hunt_dp.py): the clocks of a sample of the laboratory (lab/body), for the monsters of R2
scoreboard players remove @s le.lcd 2
execute if score #hunt_hit le.hun matches 1.. run scoreboard players remove #hunt_hit le.hun 1
execute if score @s le.lfl matches 1.. run function last_ember:contract/r2/flash
