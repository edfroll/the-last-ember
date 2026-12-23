# T-047: every tick of his dying
schedule function last_ember:isle/boss_tick 1t replace
scoreboard players add #die le.is 1
execute as @e[type=minecraft:elder_guardian,tag=le.is_boss,limit=1] at @s run function last_ember:isle/boss_sink
execute if score #die le.is matches 40.. in minecraft:overworld run function last_ember:isle/boss_win
