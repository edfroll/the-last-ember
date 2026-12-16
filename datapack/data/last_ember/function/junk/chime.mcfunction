# T-038: as a player within 6 of a pendant (every 10 ticks): the chime at the nearest pendant every 4..8 s, only for this player
scoreboard players add @s le.jch 0
scoreboard players remove @s le.jch 1
execute if score @s le.jch matches 1.. run return 0
execute store result score @s le.jch run random value 8..16
execute at @e[type=minecraft:item_display,tag=le.jpend,distance=..6,sort=nearest,limit=1] run playsound minecraft:block.amethyst_block.chime ambient @s ~ ~ ~ 0.4
scoreboard players add #chimes le.jnk 1
