# T-054: once a second: #r3 le.reg = a living player is in Р3. Cells of 64 (coordinate + 8192) / 64: x -1600..1599, z -1600..-833 (the last cell
# holds the northern half of the Wall too, the box cuts it at the axis z -870). `@a` finds a dead player, `@e[type=player]` does not.
# Nobody there: this line and region/r3_unhat are all it costs (a mob in our hat may have left Р3 after the last player)
schedule function last_ember:region/r3_second 20t replace
scoreboard players operation #r3 le.reg = #r3_hold le.reg
execute as @a[scores={le.pcx=103..152,le.pcz=103..114},gamemode=!spectator] at @s if dimension minecraft:overworld if entity @s[x=-1600,y=-64,z=-1600,dx=3199,dy=2000,dz=729] if entity @e[type=minecraft:player,distance=..0.1] run scoreboard players set #r3 le.reg 1
execute in minecraft:overworld run function last_ember:region/r3_unhat
# T-056: the plain before the Wall, the Black Post and the Gates (they lie on both sides of the axis, #r3 does not see them): the cells 117..129 x 113..116
execute if entity @a[scores={le.pcx=117..129,le.pcz=113..116},gamemode=!spectator] in minecraft:overworld run function last_ember:post/second
execute if score #r3 le.reg matches 0 run return 0
execute if score #r3q le.reg matches 0 run function last_ember:region/r3_quick
execute in minecraft:overworld run function #last_ember:r3/second
