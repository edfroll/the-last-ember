# generated (tools/build/hunt_dp.py): 1 = she may be here: her water or 6 of the shore; not near the stone, the hidden bridge, the bonfire; not beyond her leash
execute unless entity @s[x=-956,y=40,z=-222,dx=67,dy=30,dz=29.65] run return 0
execute positioned -944 51 -213 unless entity @s[distance=..31] run return 0
execute positioned -923.5 ~ -227.5 if entity @s[distance=..12] run return 0
execute positioned -919 ~ -219 if entity @s[distance=..8] run return 0
execute positioned -916 ~ -213 if entity @s[distance=..7] run return 0
execute positioned -912 ~ -205 if entity @s[distance=..7] run return 0
execute positioned -912 ~ -201 if entity @s[distance=..6] run return 0
execute positioned -929.5 ~ -194.5 if entity @s[distance=..6] run return 0
execute positioned ~ 52 ~ if block ~ ~ ~ minecraft:water run return 1
execute positioned ~ 52 ~ if block ~ ~ ~ #last_ember:blink_pass run return 0
execute positioned ~ 53 ~ unless block ~ ~ ~ #last_ember:blink_pass run return 0
execute positioned ~ 54 ~ unless block ~ ~ ~ #last_ember:blink_pass run return 0
return 1
