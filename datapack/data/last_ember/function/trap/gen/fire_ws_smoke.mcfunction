# generated: ws_smoke fired by a link or by the admin (any context)
execute unless score #ws_smoke_st le.tr matches 0 run return 0
execute if score #gt le.e < #ws_smoke_cd le.tr run return 0
scoreboard players set #ws_smoke_st le.tr 1
scoreboard players set #any le.tr 1
scoreboard players set #ws_smoke_t le.tr 0
scoreboard players operation #ws_smoke_cd le.tr = #gt le.e
scoreboard players add #ws_smoke_cd le.tr 400
