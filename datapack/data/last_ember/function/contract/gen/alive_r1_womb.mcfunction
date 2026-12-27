# generated: as the main monster of r1_womb, every second
scoreboard players set #r1_womb_gn le.ct 0
execute if score @s le.ls matches 2 as @a[gamemode=!spectator,gamemode=!creative,distance=..24] run function last_ember:contract/gen/part_r1_womb
execute if score @s le.ls matches 2 if score #r1_womb_s le.ct matches 2..3 run function last_ember:contract/gen/fight_r1_womb
execute in minecraft:overworld positioned -346 131 315 unless entity @a[gamemode=!spectator,gamemode=!creative,distance=..48] run return run function last_ember:contract/gen/return_r1_womb
execute if score #online le.ct matches ..1 unless entity @a[gamemode=!spectator,gamemode=!creative,distance=..24] run return run function last_ember:contract/gen/return_r1_womb
# (no ritual)
# -
# -
execute if score @s le.ls matches 0 if entity @a[gamemode=!spectator,gamemode=!creative,distance=..40] if predicate last_ember:chance_30 run playsound last_ember:creature.rotfiend.vo_breath hostile @a[distance=..40] ~ ~ ~ 1.2 0.8
