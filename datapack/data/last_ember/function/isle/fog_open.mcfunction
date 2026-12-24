# T-047: as/at the player before whom the mist parts: for ever, for everybody
scoreboard players set #fog le.is 1
data modify storage last_ember:isle fog set value 1
title @a[distance=..64] actionbar {"text":"Туман расступился. Он знает эту воду.","color":"aqua","italic":true}
execute as @a[distance=..64] at @s run playsound minecraft:block.conduit.activate ambient @s ~ ~ ~ 1.4 0.6
particle minecraft:cloud ~ ~1 ~ 6 1 6 0.12 120 force @a[distance=..64]
