# as/at a player waist-deep in the lake (le.hlw seconds): after 3 s poison and withering go; 10 s without damage: regeneration I while he stays.
# Regeneration I heals when 50, 100, 150... ticks of it are left: given anew every second it would heal every second. So 10 s at a time;
# the ashborn 4 s in every 5 (one point of health in 5 s instead of 2.5)
execute if score @s le.hlw matches 3.. run effect clear @s minecraft:poison
execute if score @s le.hlw matches 3.. run effect clear @s minecraft:wither
execute if score @s le.hlq matches ..9 run return 0
scoreboard players operation #r le.hl = @s le.hlr
scoreboard players operation #r le.hl %= #10 le.hl
execute if entity @s[tag=!le.race.ashborn] if score #r le.hl matches 0 run effect give @s minecraft:regeneration 10 0 true
scoreboard players operation #r le.hl %= #5 le.hl
execute if entity @s[tag=le.race.ashborn] if score #r le.hl matches 0 run effect give @s minecraft:regeneration 4 0 true
scoreboard players add @s le.hlr 1
particle minecraft:end_rod ~ ~0.9 ~ 0.4 0.1 0.4 0.01 2
