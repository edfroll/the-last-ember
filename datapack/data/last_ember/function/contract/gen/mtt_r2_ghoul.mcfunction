# generated: mt_r2_ghoul in the tick of ten: is it still here, the health, the leash, the slow clocks
execute if function last_ember:contract/r2/gap run return run function last_ember:contract/gen/return_r2_ghoul
execute unless score @s le.ls matches 2 run return run function last_ember:contract/k/harbor_ghoul/still
scoreboard players operation #t20 le.ct = #gt le.l
scoreboard players operation #t20 le.ct %= #20 le.hun
execute if score #hunt_hit le.hun matches 1.. run scoreboard players set #t20 le.ct 0
execute if score #t20 le.ct matches 0 if function last_ember:contract/gen/mh_r2_ghoul run return 1
function last_ember:contract/k/harbor_ghoul/pre
execute unless score #noleash le.ct matches 1 in minecraft:overworld positioned -1272 61 158 unless entity @s[distance=..32] facing -1272 61 158 run tp @s ^ ^ ^1.5
function last_ember:contract/k/harbor_ghoul/tick10
function last_ember:contract/r2/rest
function last_ember:contract/r2/rest10
