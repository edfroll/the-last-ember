# macro slot: the item of storage last_ember:pt it replaces the item in container slot $(slot) of the player (through a marker armor stand)
# (T-041) `at @s`: the cycle runs at the world spawn, whose chunk is not loaded while everybody is in another region: the stand was not summoned
data remove storage last_ember:pt it.Slot
execute at @s run summon minecraft:armor_stand ~ ~ ~ {Marker:1b,Invisible:1b,NoGravity:1b,Tags:["le.ptmp"]}
execute at @s run data modify entity @e[type=minecraft:armor_stand,tag=le.ptmp,limit=1,distance=..1] equipment.mainhand set from storage last_ember:pt it
$execute at @s run item replace entity @s container.$(slot) from entity @e[type=minecraft:armor_stand,tag=le.ptmp,limit=1,distance=..1] weapon.mainhand
execute at @s run kill @e[type=minecraft:armor_stand,tag=le.ptmp,distance=..1]
