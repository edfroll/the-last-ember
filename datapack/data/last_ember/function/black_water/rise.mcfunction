# T-043: as/at the player over the deep: two drowned come up from below, again after 20 s, at most 6 in the lake (the vanilla ones count)
execute if score #cd le.bw > #gt le.bw run return 0
execute if score #df le.bw matches 0 run return 0
function last_ember:black_water/gen/count_drowned
# six are there already (the vanilla ones fill the lake by themselves): the two farthest of them dive and these come up instead
execute if score #dr le.bw matches 7.. run function last_ember:black_water/gen/too_many
execute if score #dr le.bw matches 5.. as @e[type=minecraft:drowned,tag=le.bwdr,distance=12..110,sort=furthest,limit=2] at @s run function last_ember:black_water/vanish
execute if score #dr le.bw matches 5.. run function last_ember:black_water/gen/count_drowned
execute if score #dr le.bw matches 6.. run return 0
scoreboard players operation #cd le.bw = #gt le.bw
scoreboard players add #cd le.bw 400
scoreboard players add #rises le.bw 1
scoreboard players set #n le.bw 2
execute if score #dr le.bw matches 5 run scoreboard players set #n le.bw 1
execute positioned ~3 45 ~2 run function last_ember:black_water/rise_one
execute positioned ~-3 45 ~-2 run function last_ember:black_water/rise_one
execute positioned ~-3 45 ~3 run function last_ember:black_water/rise_one
execute positioned ~3 45 ~-3 run function last_ember:black_water/rise_one
playsound minecraft:entity.drowned.ambient_water hostile @a[distance=..24] ~ ~-2 ~ 1 0.6
particle minecraft:bubble ~ 52.6 ~ 2.5 0.2 2.5 0.02 60 force @a[distance=..32]
