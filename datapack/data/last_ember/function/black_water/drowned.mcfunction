# as a drowned of the lake (ours or a vanilla one), every second: no trident here; nobody within 40 for 30 s: it goes down for good
execute unless entity @s[tag=le.bwdr] run item replace entity @s weapon.mainhand with minecraft:air
tag @s add le.bwdr
execute if entity @a[distance=..40,gamemode=!spectator] run return run scoreboard players set @s le.bwd 0
scoreboard players add @s le.bwd 1
execute if score @s le.bwd matches 30.. run function last_ember:black_water/vanish
