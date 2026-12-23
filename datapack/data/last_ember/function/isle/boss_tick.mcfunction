# T-047: every tick of the fight: his own death (500), the half, the glow of his eye in the dark, the leash
execute unless score #st le.is matches 1 run return 0
schedule function last_ember:isle/boss_tick 1t replace
execute if score #r2 le.reg matches 1 run scoreboard players set #al le.is 0
execute unless score #r2 le.reg matches 1 run return run function last_ember:isle/boss_alone
execute if score #die le.is matches 0.. run return run function last_ember:isle/boss_dying
execute as @e[type=minecraft:elder_guardian,tag=le.is_boss,limit=1] at @s run function last_ember:isle/boss_body
