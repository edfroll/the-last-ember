# T-038: as the head marker at the dealer's head: face the nearest player within 6 (eyes), the yaw relative to the counter (135),
# clamped to +-60, in buckets of 15 -> #k 0..8
execute facing entity @p[gamemode=!spectator,distance=..6] eyes run tp @s ~ ~ ~ ~ ~
execute store result score #y le.jnk run data get entity @s Rotation[0] 1
scoreboard players remove #y le.jnk 135
execute if score #y le.jnk matches 181.. run scoreboard players remove #y le.jnk 360
execute if score #y le.jnk matches ..-181 run scoreboard players add #y le.jnk 360
execute if score #y le.jnk matches 61.. run scoreboard players set #y le.jnk 60
execute if score #y le.jnk matches ..-61 run scoreboard players set #y le.jnk -60
scoreboard players add #y le.jnk 67
scoreboard players set #k le.jnk 15
scoreboard players operation #y le.jnk /= #k le.jnk
scoreboard players operation #k le.jnk = #y le.jnk
