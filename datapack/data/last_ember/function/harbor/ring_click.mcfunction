# T-045: advancement reward: a player right-clicked a ring in the floor: the work begins (3 s, harbor/work), if its chain still holds
advancement revoke @s only last_ember:harbor/ring
execute at @s run scoreboard players operation #i le.hb = @e[type=minecraft:interaction,tag=le.hbring,distance=..6,sort=nearest,limit=1] le.hbi
execute if score #i le.hb matches 1 if score #c1 le.hb matches 0 run return 0
execute if score #i le.hb matches 2 if score #c2 le.hb matches 0 run return 0
execute if score #i le.hb matches 3 if score #c3 le.hb matches 0 run return 0
execute if score #i le.hb matches 4 if score #c4 le.hb matches 0 run return 0
execute if score @s le.hbr = #i le.hb run return 0
scoreboard players operation @s le.hbr = #i le.hb
scoreboard players set @s le.hbw 0
playsound minecraft:block.chain.step block @a[distance=..16] ~ ~ ~ 1.4 0.6
