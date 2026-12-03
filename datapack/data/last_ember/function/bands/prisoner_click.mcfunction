# T-036: a player clicked the prisoner (advancement bands/prisoner): a raider within 16 - «wait»; else freed (once per world, the first
# clicker: the window names the next camp of the band, the reward); freed and still there - «thanks»
advancement revoke @s only last_ember:bands/prisoner
execute if score #pr le.bd matches 1 run return run function last_ember:bands/prisoner_thanks
execute unless score #pr le.bd matches 0 run return 0
execute in minecraft:overworld if function last_ember:bands/gen/prisoner_near_band run return run function last_ember:bands/prisoner_wait
scoreboard players set #pr le.bd 1
scoreboard players add #frees le.bd 1
function last_ember:bands/save
execute as @e[type=minecraft:villager,tag=le.bprisoner] run data merge entity @s {CustomName:{"text":"Коробейник Ян","color":"gold"}}
scoreboard players operation #nx le.bd = #camp le.bd
scoreboard players operation #nx le.bd %= #3 le.bd
scoreboard players add #nx le.bd 1
function last_ember:bands/gen/free_dialog
execute at @s run function last_ember:give/loot {table:"last_ember:bands/prisoner_r1",need:3}
execute at @e[type=minecraft:villager,tag=le.bprisoner,limit=1] run playsound minecraft:block.chain.break neutral @a[distance=..16] ~ ~1 ~ 1 0.8
