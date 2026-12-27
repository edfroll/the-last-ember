# generated: thorns_slits fired by a link or by the admin (any context)
execute unless score #thorns_slits_st le.tr matches 0 run return 0
execute if score #gt le.e < #thorns_slits_cd le.tr run return 0
scoreboard players set #thorns_slits_st le.tr 1
scoreboard players set #any le.tr 1
scoreboard players set #thorns_slits_t le.tr 0
scoreboard players operation #thorns_slits_cd le.tr = #gt le.e
scoreboard players add #thorns_slits_cd le.tr 200
execute as @a[x=-1030,y=256,z=-187,dx=8,dy=2,dz=3] run scoreboard players set @s le.tbud 0
execute as @a[x=-1030,y=256,z=-187,dx=8,dy=2,dz=3] run function last_ember:trap/shield
execute positioned -1026 256 -186 run playsound minecraft:block.dispenser.fail block @a[distance=..16] ~ ~ ~ 0.8 1.4
