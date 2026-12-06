# generated: only one of the two in time: it goes out again
scoreboard players set #r1_leshy_braziers_tb le.ct 0
execute in minecraft:overworld run setblock -303 90 -8 minecraft:campfire[lit=false,facing=north]
execute in minecraft:overworld positioned -303 90 -8 run playsound minecraft:block.fire.extinguish block @a[distance=..16] ~ ~ ~ 1 0.8
execute in minecraft:overworld positioned -303 90 -8 run title @a[distance=..16] actionbar {"text": "Две старые жаровни. Дровосеки разжигали их вдвоём.", "color": "gray"}
