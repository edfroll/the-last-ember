# generated: pt_arrows fired by a link or by the admin (any context)
execute unless score #pt_arrows_st le.tr matches 0 run return 0
execute if score #gt le.e < #pt_arrows_cd le.tr run return 0
scoreboard players set #pt_arrows_st le.tr 1
scoreboard players set #any le.tr 1
scoreboard players set #pt_arrows_t le.tr 0
scoreboard players operation #pt_arrows_cd le.tr = #gt le.e
scoreboard players add #pt_arrows_cd le.tr 200
execute as @a[x=140,y=110,z=-377,dx=6,dy=3,dz=4] run scoreboard players set @s le.tbud 0
execute as @a[x=140,y=110,z=-377,dx=6,dy=3,dz=4] run function last_ember:trap/shield
execute positioned 143 110 -375 run playsound minecraft:block.dispenser.fail block @a[distance=..16] ~ ~ ~ 0.8 1.4
