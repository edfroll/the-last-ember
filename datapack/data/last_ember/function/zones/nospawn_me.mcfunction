# as/at a player: the square of 4 x 4 cells he is in (tools/gen_zones.py: gen/n), not again when the player before him was in the same
execute if entity @s[gamemode=creative] run function last_ember:zones/locate_me
execute if entity @s[gamemode=spectator] run function last_ember:zones/locate_me
scoreboard players operation #x le.z = @s le.pcx
scoreboard players operation #zz le.z = @s le.pcz
scoreboard players operation #x le.z /= #4 le.z
scoreboard players operation #zz le.z /= #4 le.z
execute if score #x le.z = #nx le.z if score #zz le.z = #nz le.z run return 0
scoreboard players operation #nx le.z = #x le.z
scoreboard players operation #nz le.z = #zz le.z
data modify storage last_ember:zt a.d set value "o"
execute if dimension minecraft:the_nether run data modify storage last_ember:zt a.d set value "n"
execute if dimension minecraft:the_end run data modify storage last_ember:zt a.d set value "e"
execute store result storage last_ember:zt a.x int 1 run scoreboard players get #x le.z
execute store result storage last_ember:zt a.z int 1 run scoreboard players get #zz le.z
function last_ember:zones/run_n with storage last_ember:zt a
