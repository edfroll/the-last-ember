# generated (tools/build/hunt_dp.py): somebody walks over it: the fight; ten seconds of rumble before it comes up
scoreboard players set @s le.ls 2
scoreboard players set @s le.lt 0
scoreboard players set @s le.hus 2
scoreboard players set @s le.hut 0
scoreboard players set #c_first le.hun 200
scoreboard players set #c_sil le.hun 0
execute store result score @s le.lhp run data get entity @s Health
execute positioned ~ 62 ~ run playsound last_ember:creature.scolopendromorph.combat_eruption_additional hostile @a[distance=..64] ~ ~ ~ 2 0.6
