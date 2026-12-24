# T-049: every second: the seats of the sitting sleepers (armor stands le.ebseat) without their rider go (woken, killed, vanished)
tag @e[type=minecraft:armor_stand,tag=le.ebseat] add le.ebso
execute as @e[type=minecraft:armor_stand,tag=le.ebseat] on passengers on vehicle run tag @s remove le.ebso
kill @e[type=minecraft:armor_stand,tag=le.ebso]
