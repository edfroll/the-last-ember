# T-047: as/at the keeper: his true health is 0: he stops, sinks for two seconds
scoreboard players set #die le.is 0
data merge entity @s {NoAI:1b,Invulnerable:1b,CustomNameVisible:0b}
playsound minecraft:entity.elder_guardian.death hostile @a[distance=..48] ~ ~ ~ 3 0.6
schedule function last_ember:isle/boss_tick 1t replace
