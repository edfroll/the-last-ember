# T-043: as/at a vial of the holy water that fell into the lake: it is gone, the empty bottle goes back to who threw it, the piles shine for
# 30 s from now (another vial lengthens it, nothing adds up)
execute on origin at @s run function last_ember:give/loot {table:"last_ember:holy/bottle",need:1}
particle minecraft:end_rod ~ 53 ~ 0.3 0.1 0.3 0.05 25 force @a[distance=..48]
playsound minecraft:block.amethyst_block.resonate block @a[distance=..48] ~ ~ ~ 1.5 0.7
kill @s
scoreboard players operation #glow le.bw = #gt le.bw
scoreboard players add #glow le.bw 600
scoreboard players add #vials le.bw 1
function last_ember:black_water/gen/glow_on
# T-050: the maiden of the lake is seen without light
function last_ember:contract/k/lake_maiden/vial
