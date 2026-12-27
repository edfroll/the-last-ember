# macro s = the slot, as/at a player who is not in the cell of storage zt s<slot> (he moved, somebody else used the slot, a new world): the cell from his
# NBT -> the storage and his scores le.pcx, le.pcz (the regions read them, T-042), then zones/run again
function last_ember:zones/locate
scoreboard players operation @s le.pcx = #x le.z
scoreboard players operation @s le.pcz = #zz le.z
$data modify storage last_ember:zt s$(s) set value {s:$(s),k:"none",t:"none",c:"none",dim:"minecraft:overworld"}
$execute if dimension minecraft:the_nether run data modify storage last_ember:zt s$(s).dim set value "minecraft:the_nether"
$execute if dimension minecraft:the_end run data modify storage last_ember:zt s$(s).dim set value "minecraft:the_end"
$data modify storage last_ember:zt a.s set value $(s)
function last_ember:zones/names with storage last_ember:zt a
scoreboard players operation #x le.z *= #64 le.z
scoreboard players operation #zz le.z *= #64 le.z
scoreboard players remove #x le.z 8193
$execute store result storage last_ember:zt s$(s).u int 1 run scoreboard players get #x le.z
scoreboard players remove #zz le.z 8193
$execute store result storage last_ember:zt s$(s).v int 1 run scoreboard players get #zz le.z
$function last_ember:zones/run with storage last_ember:zt s$(s)
