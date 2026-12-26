# every tick while there is a pearl or a crystal: is a pearl in flight; an End crystal blows up at a touch: near a zone it goes at once
# (TNT and TNT minecarts, a fuse of 10 ticks at least, in zones/fifth)
execute store success score #pearl le.z if entity @e[type=minecraft:ender_pearl,limit=1]
execute store success score #fly le.z if entity @e[type=minecraft:end_crystal,limit=1]
execute if score #fly le.z matches 1 as @e[type=minecraft:end_crystal] at @s run function last_ember:zones/explosive
execute if score #pearl le.z matches 1 run scoreboard players set #fly le.z 1
