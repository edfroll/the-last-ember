# a player punched an interaction since the last tick: which hit boxes of a scolopendra were it (T-050: they were asked every tick, their NBT is dear)
scoreboard players set #boxhit le.l 0
execute as @e[type=minecraft:interaction,tag=le.hbox] if data entity @s attack run function last_ember:lab/cent/box_hit
