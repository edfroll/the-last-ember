# generated: ws_arrows fired by a link or by the admin (any context)
execute unless score #ws_arrows_st le.tr matches 0 run return 0
execute if score #gt le.e < #ws_arrows_cd le.tr run return 0
scoreboard players set #ws_arrows_st le.tr 1
scoreboard players set #any le.tr 1
scoreboard players set #ws_arrows_t le.tr 0
scoreboard players operation #ws_arrows_cd le.tr = #gt le.e
scoreboard players add #ws_arrows_cd le.tr 200
execute as @a[x=-935,y=114,z=-487,dx=10,dy=6,dz=6] run scoreboard players set @s le.tbud 0
execute as @a[x=-935,y=114,z=-487,dx=10,dy=6,dz=6] run function last_ember:trap/shield
execute positioned -930 114 -484 run playsound minecraft:block.dispenser.fail block @a[distance=..16] ~ ~ ~ 0.8 1.4
