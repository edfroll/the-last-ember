# resolved player name (no NBT holds it): a set_name item modifier run as the player, read back from a temporary display
# (T-041) `at @s`: died runs at the world spawn, whose chunk is not loaded while everybody is in another region: the display was not summoned, the record had no
# name and urn/add (a macro) failed, the things of the trail were lost. A record always has a name now, whatever happens.
data modify storage last_ember:dt rec.name set value "?"
execute at @s run summon minecraft:item_display ~ -1000 ~ {Tags:["le.nm"],item:{id:"minecraft:stone",count:1}}
item modify entity @e[type=minecraft:item_display,tag=le.nm,limit=1] contents last_ember:owner_name
data modify storage last_ember:dt rec.name set from entity @e[type=minecraft:item_display,tag=le.nm,limit=1] item.components."minecraft:custom_name".text
kill @e[type=minecraft:item_display,tag=le.nm]
