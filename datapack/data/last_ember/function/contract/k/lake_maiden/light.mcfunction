# generated (tools/build/hunt_dp.py): who within 6 holds a light (le.hlh); #lit_r2_maiden: one who does not stand in the circle; without light she is seen 2 s more; the vial: seen anyway
tag @a[tag=le.hlh] remove le.hlh
execute as @a[gamemode=!spectator,gamemode=!creative,distance=..6] if function last_ember:contract/k/lake_maiden/holds run tag @s add le.hlh
scoreboard players set #m_lit le.hun 0
execute if entity @a[tag=le.hlh] run scoreboard players set #m_lit le.hun 1
scoreboard players set #lit_r2_maiden le.ct 0
execute positioned -937 53 -194 if entity @a[tag=le.hlh,distance=3.01..] run scoreboard players set #lit_r2_maiden le.ct 1
execute if score #m_vis le.hun matches 1.. run scoreboard players remove #m_vis le.hun 2
execute if score #m_lit le.hun matches 1 run scoreboard players set #m_vis le.hun 40
execute if score #m_vial le.hun > #gt le.l if score #m_vis le.hun matches ..2 run scoreboard players set #m_vis le.hun 4
