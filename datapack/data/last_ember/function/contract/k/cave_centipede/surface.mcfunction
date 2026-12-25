# generated (tools/build/hunt_dp.py): up it comes: 8 and the quake to everybody within 3; whom it does not hear now can ambush it (le.hhs = heard)
scoreboard players set @s le.hus 4
scoreboard players set @s le.hut 0
scoreboard players set #c_has le.hun 0
scoreboard players set #c_sil le.hun 0
scoreboard players set #c_amb le.hun 84
function last_ember:contract/k/cave_centipede/coil
tag @a remove le.hhs
tag @a[tag=le.hhd] add le.hhs
execute store result score #c_up le.hun run random value 200..280
execute if score #r2_centipede_hf le.ct matches 1 store result score #c_up le.hun run random value 160..200
scoreboard players set #c_slam le.hun 100
execute positioned ~ 62 ~ run function last_ember:lab/s/fish_emerge
execute positioned ~ 62 ~ run particle minecraft:block{block_state:"minecraft:coarse_dirt"} ~ ~0.3 ~ 1.2 0.5 1.2 0.3 90 force @a[distance=..32]
execute positioned ~ 62 ~ run particle minecraft:block{block_state:"minecraft:gravel"} ~ ~0.6 ~ 0.5 0.9 0.5 0.4 40 force @a[distance=..32]
tag @s add le.lme
execute positioned ~ 62 ~ as @a[gamemode=!spectator,gamemode=!creative,distance=..3] at @s run function last_ember:contract/k/cave_centipede/blast
tag @s remove le.lme
