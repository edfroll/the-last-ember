# generated: only one of the two in time: it goes out again
scoreboard players set #r1_leshy_braziers_ta le.ct 0
execute in minecraft:overworld run setblock -302 90 -25 minecraft:campfire[lit=false,facing=north]
execute in minecraft:overworld positioned -302 90 -25 run playsound minecraft:block.fire.extinguish block @a[distance=..16] ~ ~ ~ 1 0.8
execute in minecraft:overworld positioned -302 90 -25 run title @a[distance=..16] actionbar {"text": "Две старые жаровни. Дровосеки разжигали их вдвоём.", "color": "gray"}
