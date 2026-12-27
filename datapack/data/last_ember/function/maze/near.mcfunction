# every 5 ticks while a player is within 48 of the maze (maze/loop), in the overworld
execute store result score #gt le.mz run time query gametime
execute store result score #inmz le.mz if entity @a[x=-211,y=103,z=-491,dx=121,dy=24,dz=121,gamemode=!spectator]
execute if score #inmz le.mz matches 1.. as @a[x=-211,y=103,z=-491,dx=121,dy=24,dz=121,gamemode=!spectator] at @s run function last_ember:maze/player
function last_ember:maze/gen/pend
execute if score #inmz le.mz matches 1.. run scoreboard players add #shuf le.mz 5
execute if score #shuf le.mz matches 900.. run function last_ember:maze/shuffle_auto
execute if score #key le.mz matches 2 if entity @a[x=-150,y=112,z=-430,distance=..10,gamemode=!spectator] run function last_ember:maze/gen/wake_all
function last_ember:maze/gen/guards
function last_ember:maze/gen/roof
execute if score #t10 le.mz matches 10 run function last_ember:maze/gen/heads
