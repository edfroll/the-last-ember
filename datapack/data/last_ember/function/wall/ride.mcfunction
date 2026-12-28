# T-056: every tick of a ride: whoever has stood up sits down again at once; every second tick the cage moves
execute as @a[tag=le.lift] at @s run function last_ember:wall/keep
scoreboard players operation #s le.wl = #t le.wl
scoreboard players operation #s le.wl %= #2 le.wl
execute if score #s le.wl matches 0 run function last_ember:wall/gen/move
