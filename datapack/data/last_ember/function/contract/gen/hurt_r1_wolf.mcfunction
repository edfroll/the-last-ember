# generated: the monster of r1_wolf lost health (#h < le.chp, x10)
scoreboard players set #hurt le.ct 1
scoreboard players operation #d le.ct = @s le.chp
scoreboard players operation #d le.ct -= #h le.ct
tag @s add le.cme
execute on attacker if entity @s[type=minecraft:player] run function last_ember:contract/gen/hitby_r1_wolf
execute if score #r1_wolf_rs le.ct matches 1.. if score #h le.ct matches ..5120 run scoreboard players set #h le.ct 5120
execute store result entity @s Health float 0.1 run scoreboard players get #h le.ct
tag @s remove le.cme
tag @a remove le.catk
