# generated: as/at a player whose 'chests opened' has just grown (trap/fifth, T-053): if he looks at a cursed chest within 6 blocks he opens its curse
scoreboard players operation @s le.chopl = @s le.chop
execute in minecraft:overworld positioned -478 135 367 if entity @s[distance=..7] run function last_ember:trap/ray_chest {n:1,i:"fens_ambush"}
execute in minecraft:overworld positioned 83 215 363 if entity @s[distance=..7] run function last_ember:trap/ray_chest {n:17,i:"pt_chest"}
