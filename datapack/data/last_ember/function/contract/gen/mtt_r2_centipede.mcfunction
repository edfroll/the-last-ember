# generated: mt_r2_centipede in the tick of ten: is it still here, the health, the leash, the slow clocks
execute if function last_ember:contract/r2/gap run return run function last_ember:contract/gen/return_r2_centipede
execute unless score @s le.ls matches 2 run return run function last_ember:contract/k/cave_centipede/still
scoreboard players operation #t20 le.ct = #gt le.l
scoreboard players operation #t20 le.ct %= #20 le.hun
execute if score #hunt_hit le.hun matches 1.. run scoreboard players set #t20 le.ct 0
execute if score #t20 le.ct matches 0 if function last_ember:contract/gen/mh_r2_centipede run return 1
function last_ember:contract/k/cave_centipede/pre
execute unless score #noleash le.ct matches 1 in minecraft:overworld positioned -854 62 -236 unless entity @s[distance=..32] facing -854 62 -236 run tp @s ^ ^ ^1.5
function last_ember:contract/k/cave_centipede/tick10
function last_ember:contract/r2/rest
function last_ember:contract/r2/rest10
