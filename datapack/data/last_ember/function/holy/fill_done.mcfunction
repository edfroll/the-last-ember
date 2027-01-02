# as/at a player: 3 s are over: one empty bottle out of the hand that holds it, the vial into the bag (at his feet when it is full: give/loot),
# the font gives him the next one in 5 minutes
scoreboard players set @s le.hlf 0
execute if items entity @s weapon.mainhand minecraft:glass_bottle run scoreboard players set #h le.hl 1
execute unless items entity @s weapon.mainhand minecraft:glass_bottle run scoreboard players set #h le.hl 0
execute if score #h le.hl matches 1 run item modify entity @s weapon.mainhand last_ember:holy/one_less
execute if score #h le.hl matches 0 run item modify entity @s weapon.offhand last_ember:holy/one_less
function last_ember:give/loot {table:"last_ember:holy/vial",need:1}
scoreboard players operation @s le.hlc = #gt le.e
scoreboard players add @s le.hlc 6000
scoreboard players set @s le.line 3
title @s actionbar {"text":"▮▮▮▮▮▮▮▮▮▮▮▮","color":"aqua"}
playsound minecraft:block.amethyst_block.chime player @a[distance=..16] ~ ~ ~ 1 1.2
scoreboard players add #filled le.hl 1
