# generated (tools/build/hunt_dp.py): every second after the cure: Liv is there exactly once; nobody within 32 of the shore: she has gone to the valley
function last_ember:contract/r2/third
execute as @e[tag=le.livnpc] unless score @s le.liv = #livg le.ct run function last_ember:contract/r1/gone
execute if score #liv le.ct matches 1 positioned -935.5 53 -191.5 unless entity @a[gamemode=!spectator,distance=..32] run return run function last_ember:contract/r2/liv_home
execute if score #liv le.ct matches 1 unless loaded -936 53 -192 run return 0
execute if score #liv le.ct matches 2 unless loaded -912 81 -62 run return 0
execute store result score #dn le.ct if entity @e[tag=le.livnpc]
execute if score #dn le.ct matches 2 run return run scoreboard players set #livm le.ct 0
scoreboard players add #livm le.ct 1
execute if score #livm le.ct matches 3.. run function last_ember:contract/r2/liv_again
