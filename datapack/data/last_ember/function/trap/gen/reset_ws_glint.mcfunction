# generated: ws_glint back to the start
scoreboard players set #ws_glint_st le.tr 0
scoreboard players set #ws_glint_t le.tr 0
scoreboard players set #ws_glint_cd le.tr 0
scoreboard players set #ws_glint_st le.tr 0
execute in minecraft:overworld run kill @e[type=minecraft:interaction,tag=le.ft,scores={le.tid=26}]
execute in minecraft:overworld run kill @e[type=minecraft:item_display,tag=le.ftd,scores={le.tid=26}]
scoreboard players set #ws_glint_bl le.tr 0
