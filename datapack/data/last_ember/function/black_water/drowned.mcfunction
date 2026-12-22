# as a drowned of the lake (ours or a vanilla one), every second: nobody within 40 for 30 s: it goes down for good
execute if entity @a[distance=..40,gamemode=!spectator] run return run scoreboard players set @s le.bwd 0
scoreboard players add @s le.bwd 1
execute if score @s le.bwd matches 30.. run function last_ember:black_water/vanish
