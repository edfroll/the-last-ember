# T-045: once a second while a living player is in Р2 (tag r2/second), in the overworld
execute store success score #near le.hb run function last_ember:harbor/gen/in
execute if score #near le.hb matches 0 run return run scoreboard players set #fl le.hb 0
scoreboard players enable @a le.hbtrig
execute store result score #df le.hb run difficulty
execute store result score #day le.hb run time query time
scoreboard players operation #t le.hb = #day le.hb
scoreboard players operation #t le.hb %= #24000 le.hb
scoreboard players operation #day le.hb /= #24000 le.hb
execute if data storage last_ember:keys k.anchor_drowned{got:1b} run scoreboard players set #key le.hb 1
execute if score #key le.hb matches 1 if data storage last_ember:keys k.anchor_drowned{got:0b} run scoreboard players set #key le.hb 0
execute if function last_ember:harbor/gen/anchor_near run function last_ember:harbor/gen/anchor
function last_ember:harbor/gen/ents
execute if score #lit le.hb matches 1 run function last_ember:harbor/dawn
function last_ember:harbor/gen/light
function last_ember:harbor/gen/lamps
function last_ember:harbor/gen/boats
function last_ember:harbor/gen/fish
function last_ember:harbor/drowned
execute if score #night le.hb matches 1 if score #faded le.hb matches 0 as @a[gamemode=!spectator,x=-1352,y=45,z=94,dx=168,dy=95,dz=134] at @s run function last_ember:harbor/bubbles
function last_ember:harbor/gen/colossus
