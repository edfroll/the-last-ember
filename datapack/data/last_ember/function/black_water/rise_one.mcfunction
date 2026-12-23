# at a point of the bed: one of the drowned, when water stands there and somebody is still to come
execute if score #n le.bw matches ..0 run return 0
execute unless block ~ ~ ~ minecraft:water run return 0
execute unless block ~ ~1 ~ minecraft:water run return 0
scoreboard players remove #n le.bw 1
summon minecraft:drowned ~ ~ ~ {Tags:["le.bwdr","le.bwup","le.noelite","le.rolled","le.eq_done"],Motion:[0.0,0.6,0.0]}
