# generated: as the main monster of r1_leshy, every second
scoreboard players set #r1_leshy_gn le.ct 0
execute if score @s le.ls matches 2 as @a[gamemode=!spectator,gamemode=!creative,distance=..24] run function last_ember:contract/gen/part_r1_leshy
execute if score @s le.ls matches 2 if score #r1_leshy_s le.ct matches 2..3 run function last_ember:contract/gen/fight_r1_leshy
execute in minecraft:overworld positioned -296 89 -16 unless entity @a[gamemode=!spectator,gamemode=!creative,distance=..48] run return run function last_ember:contract/gen/return_r1_leshy
execute if score #online le.ct matches ..1 unless entity @a[gamemode=!spectator,gamemode=!creative,distance=..24] run return run function last_ember:contract/gen/return_r1_leshy
# (no ritual)
# -
execute if entity @s[tag=le.cweak] run function last_ember:contract/gen/weak_tick_r1_leshy
execute if score @s le.ls matches 0 if entity @a[gamemode=!spectator,gamemode=!creative,distance=..40] if predicate last_ember:chance_30 run playsound last_ember:creature.leshen.mv_wood_stress hostile @a[distance=..40] ~ ~ ~ 1.2 0.8
