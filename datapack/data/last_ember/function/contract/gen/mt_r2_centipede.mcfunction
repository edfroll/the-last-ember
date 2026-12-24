# generated: as the main monster of r2_centipede at itself, every tick (from lab/body)
execute if score @s le.ls matches 3 run return 0
execute store result score #h le.ct run data get entity @s Health 10
execute if score #h le.ct < @s le.chp run function last_ember:contract/gen/hurt_r2_centipede
scoreboard players operation @s le.chp = #h le.ct
execute if function last_ember:contract/k/cave_centipede/pre run return 1
execute if score #r2_centipede_hf le.ct matches 0 if score #h le.ct matches ..5800 run function last_ember:contract/gen/half_r2_centipede
scoreboard players operation #t10 le.ct = #gt le.l
scoreboard players operation #t10 le.ct %= #10 le.ct
execute if score #t10 le.ct matches 0 unless score #noleash le.ct matches 1 in minecraft:overworld positioned -854 62 -236 unless entity @s[distance=..32] facing -854 62 -236 run tp @s ^ ^ ^1.5
execute if score #t10 le.ct matches 0 run function last_ember:contract/k/cave_centipede/tick10
return 0
