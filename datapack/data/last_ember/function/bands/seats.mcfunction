# T-036: every second: the seats of the sitting sleepers (armor stands le.bdseat) without their rider go (woken, killed, vanished)
tag @e[type=minecraft:armor_stand,tag=le.bdseat] add le.bdso
execute as @e[type=minecraft:armor_stand,tag=le.bdseat] on passengers on vehicle run tag @s remove le.bdso
kill @e[type=minecraft:armor_stand,tag=le.bdso]
