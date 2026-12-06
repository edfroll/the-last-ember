# generated: as the main monster of r1_wolf at itself, every tick (from lab/body)
execute if score @s le.ls matches 3 run return 0
execute store result score #h le.ct run data get entity @s Health 10
execute if score #h le.ct < @s le.chp run function last_ember:contract/gen/hurt_r1_wolf
scoreboard players operation @s le.chp = #h le.ct
execute if function last_ember:contract/k/heath_wolf/pre run return 1
execute if score #r1_wolf_hf le.ct matches 0 if score #h le.ct matches ..5600 run function last_ember:contract/gen/half_r1_wolf
scoreboard players operation #t10 le.ct = #gt le.l
scoreboard players operation #t10 le.ct %= #10 le.ct
execute if score #t10 le.ct matches 0 unless score #noleash le.ct matches 1 in minecraft:overworld positioned 117 75 -483 unless entity @s[distance=..32] facing 117 75 -483 run tp @s ^ ^ ^1.5
execute if score #t10 le.ct matches 0 run function last_ember:contract/k/heath_wolf/tick10
return 0
