# T-056: as the interaction: the line for the player who clicked
title @a[tag=le.wlme] actionbar {text:"Клеть заперта. Её отпирает командир.",color:"gray"}
execute at @s run playsound minecraft:block.chain.hit block @a[distance=..10] ~ ~ ~ 0.8 0.6
