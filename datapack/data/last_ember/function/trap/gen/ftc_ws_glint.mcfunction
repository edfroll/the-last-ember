# as the treasure's interaction at itself, the player is @a[tag=le.clicker]
execute unless score #ws_glint_st le.tr matches 0 run return 0
execute if score #path_off le.tr matches 1 run return 0
execute if entity @a[tag=le.clicker,tag=le.race.halfling] run return run playsound minecraft:block.amethyst_block.chime block @a[distance=..8] ~ ~ ~ 0.6 1.8
scoreboard players set #ws_glint_st le.tr 2
particle minecraft:block{block_state:"minecraft:gold_block"} ~ ~0.3 ~ 0.3 0.3 0.3 0.1 30 force
particle minecraft:poof ~ ~0.3 ~ 0.3 0.3 0.3 0.05 12 force
playsound minecraft:block.sand.break block @a[distance=..16] ~ ~ ~ 1 0.7
execute in minecraft:overworld run kill @e[type=minecraft:item_display,tag=le.ftd,scores={le.tid=26}]
kill @s
function last_ember:trap/gen/fire_ws_arrows
