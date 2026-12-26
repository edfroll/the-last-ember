# T-024: every 5 ticks: players in the maze (dead-end statues: gaze and heads), pending rebuilds, the shuffle every 45 s while somebody
# is inside, the guards, the roof (maze/near, T-053: only while a player is within 48 of the maze); every second the sync of what stands with the state
execute in minecraft:overworld store success score #near le.mz if entity @a[x=-259,y=-64,z=-539,dx=217,dy=400,dz=217]
execute if score #near le.mz matches 0 in minecraft:overworld run return run function last_ember:maze/far
schedule function last_ember:maze/loop 5t replace
scoreboard players add #t10 le.mz 5
execute if score #t10 le.mz matches 20.. run scoreboard players set #t10 le.mz 0
execute in minecraft:overworld run function last_ember:maze/near
execute if score #t10 le.mz matches 0 in minecraft:overworld run function last_ember:maze/second
