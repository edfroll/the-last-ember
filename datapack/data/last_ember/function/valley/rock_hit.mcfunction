# as/at a player a boulder rolled over (valley/gen/r<k>_<t>; #rt = the tick of the rockfall): at most 2 hits in one rockfall, 10 ticks apart,
# never below a heart (trap/shield; with a heart or less only the sound). A damage type of our own: the vanilla falling_block pushes a player
# without a source in a random direction, and here is a drop beside the road
execute if score @s le.rkh matches 2.. run return 0
scoreboard players operation #d le.vl = #rt le.vl
scoreboard players operation #d le.vl -= @s le.rkt
execute if score #d le.vl matches ..9 run return 0
scoreboard players add @s le.rkh 1
scoreboard players operation @s le.rkt = #rt le.vl
playsound minecraft:block.stone.break player @a[distance=..16] ~ ~ ~ 1 0.6
execute store result score #h le.vl run data get entity @s Health
execute if score #h le.vl matches ..2 run return 0
function last_ember:trap/shield
damage @s 5 last_ember:rockfall
