# generated (tools/build/hunt_dp.py): half of its health: two of the drowned come up, once
playsound last_ember:creature.alghoul.short_taunt hostile @a[distance=..64] ~ ~ ~ 2.4 0.7
$execute at @a[gamemode=!spectator,gamemode=!creative,distance=..32,sort=nearest,limit=1] run function last_ember:contract/k/harbor_ghoul/half_two {id:"$(id)"}
