# T-047: once a second while a living player is in Р2 (tag r2/second), in the overworld
execute if score #ff le.is matches 1.. run function last_ember:isle/force_tick
function last_ember:isle/gen/heads
execute if score #st le.is matches 2 as @a[tag=le.isp,gamemode=!spectator] if score @s le.isf = #won le.is at @s run function last_ember:isle/pay
execute store success score #near le.is run function last_ember:isle/gen/in
execute if score #near le.is matches 0 run scoreboard players set #temple le.is 0
execute if score #near le.is matches 0 if score #st le.is matches 1 run return run function last_ember:isle/boss_away
execute if score #near le.is matches 0 run return 0
execute store result score #df le.is run difficulty
execute store result score #gt le.is run time query gametime
execute if data storage last_ember:keys k.shell_sea_gods{got:1b} run scoreboard players set #key le.is 1
execute if score #key le.is matches 1 if data storage last_ember:keys k.shell_sea_gods{got:0b} run scoreboard players set #key le.is 0
function last_ember:isle/gen/ents
function last_ember:isle/gen/boats
execute store success score #temple le.is run function last_ember:isle/gen/in_t
execute if score #temple le.is matches 1 run function last_ember:isle/gen/guards
execute if function last_ember:isle/gen/hall_loaded run return run function last_ember:isle/boss_second
execute if score #st le.is matches 1 run function last_ember:isle/boss_away
