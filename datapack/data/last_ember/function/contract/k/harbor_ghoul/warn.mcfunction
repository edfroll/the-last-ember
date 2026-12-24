# generated (tools/build/hunt_dp.py): the warning, every second at its lair (#warn le.ct = the seconds left): splashes and growls under the boards
execute if score #warn le.ct matches 15 run playsound last_ember:creature.alghoul.calm_growl hostile @a[distance=..64] ~ ~ ~ 3.2 0.7
execute if score #warn le.ct matches 11 run playsound last_ember:creature.alghoul.breath hostile @a[distance=..64] ~ ~ ~ 3.2 0.7
execute if score #warn le.ct matches 7 run playsound last_ember:creature.alghoul.agressive_snarl hostile @a[distance=..64] ~ ~ ~ 3.2 0.7
execute if score #warn le.ct matches 3 run playsound last_ember:creature.alghoul.appear hostile @a[distance=..64] ~ ~ ~ 3.4 0.8
execute if score #warn le.ct matches 1..14 run playsound minecraft:entity.generic.splash hostile @a[distance=..48] ~ ~2 ~ 1.4 0.6
execute if score #warn le.ct matches 1.. run particle minecraft:bubble_pop ~ 63.05 ~ 2.5 0.05 2.5 0.02 24 force @a[distance=..64]
execute if score #warn le.ct matches 1..7 run particle minecraft:splash ~ 63.1 ~ 1.5 0.1 1.5 0.1 30 force @a[distance=..64]
