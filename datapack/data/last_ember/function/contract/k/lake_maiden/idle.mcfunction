# generated (tools/build/hunt_dp.py): lab/idle: the song is heard from where she is
execute if score #m_vis le.hun matches 1.. run return run playsound last_ember:creature.water_hag.breath_slow hostile @a[distance=..64] ~ ~ ~ 1.2 1.1
execute if score #r le.l matches 0..1 run playsound last_ember:sfx.mind.cry hostile @a[distance=..64] ~ ~ ~ 1.8 0.6
execute if score #r le.l matches 2 run playsound last_ember:creature.water_hag.vo_mumble_high hostile @a[distance=..64] ~ ~ ~ 1.8 0.75
