# T-044: as the player who takes the Drop of the Source, once per world: the key system of T-013 (got = 1b: the Call leads here no longer)
scoreboard players set #dr le.ey 3
function last_ember:altar/gen/item_drop_source with storage last_ember:keys k.drop_source
data modify storage last_ember:keys k.drop_source.got set value 1b
playsound minecraft:item.bucket.fill player @a[distance=..16] ~ ~ ~ 1 1.4
function last_ember:eyrie/gen/bowl
function last_ember:eyrie/ph_leave
