# as/at a player who fills his bottle: further than 4 from the font or no bottle in the hands: broken off, the bottle is whole
execute unless entity @e[type=minecraft:interaction,tag=le.hfont,distance=..4] run return run function last_ember:holy/fill_stop
execute unless items entity @s weapon.* minecraft:glass_bottle run return run function last_ember:holy/fill_stop
execute if entity @s[gamemode=spectator] run return run function last_ember:holy/fill_stop
scoreboard players add @s le.hlf 1
scoreboard players set @s le.line 3
execute if score @s le.hlf matches 2 run title @s actionbar [{"text":"▮▮","color":"aqua"},{"text":"▯▯▯▯▯▯▯▯▯▯","color":"dark_gray"}]
execute if score @s le.hlf matches 3 run title @s actionbar [{"text":"▮▮▮","color":"aqua"},{"text":"▯▯▯▯▯▯▯▯▯","color":"dark_gray"}]
execute if score @s le.hlf matches 4 run title @s actionbar [{"text":"▮▮▮▮","color":"aqua"},{"text":"▯▯▯▯▯▯▯▯","color":"dark_gray"}]
execute if score @s le.hlf matches 5 run title @s actionbar [{"text":"▮▮▮▮▮","color":"aqua"},{"text":"▯▯▯▯▯▯▯","color":"dark_gray"}]
execute if score @s le.hlf matches 6 run title @s actionbar [{"text":"▮▮▮▮▮▮","color":"aqua"},{"text":"▯▯▯▯▯▯","color":"dark_gray"}]
execute if score @s le.hlf matches 7 run title @s actionbar [{"text":"▮▮▮▮▮▮▮","color":"aqua"},{"text":"▯▯▯▯▯","color":"dark_gray"}]
execute if score @s le.hlf matches 8 run title @s actionbar [{"text":"▮▮▮▮▮▮▮▮","color":"aqua"},{"text":"▯▯▯▯","color":"dark_gray"}]
execute if score @s le.hlf matches 9 run title @s actionbar [{"text":"▮▮▮▮▮▮▮▮▮","color":"aqua"},{"text":"▯▯▯","color":"dark_gray"}]
execute if score @s le.hlf matches 10 run title @s actionbar [{"text":"▮▮▮▮▮▮▮▮▮▮","color":"aqua"},{"text":"▯▯","color":"dark_gray"}]
execute if score @s le.hlf matches 11 run title @s actionbar [{"text":"▮▮▮▮▮▮▮▮▮▮▮","color":"aqua"},{"text":"▯","color":"dark_gray"}]
execute if score @s le.hlf matches 12 run title @s actionbar [{"text":"▮▮▮▮▮▮▮▮▮▮▮▮","color":"aqua"},{"text":"","color":"dark_gray"}]
function last_ember:holy/gen/fill_fx
execute if score @s le.hlf matches 5 run playsound minecraft:block.pointed_dripstone.drip_water block @a[distance=..12] ~ ~ ~ 1 1.3
execute if score @s le.hlf matches 9 run playsound minecraft:block.pointed_dripstone.drip_water block @a[distance=..12] ~ ~ ~ 1 1.5
execute if score @s le.hlf matches 13.. run function last_ember:holy/fill_done
