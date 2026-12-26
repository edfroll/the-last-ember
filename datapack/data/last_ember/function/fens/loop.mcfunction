# T-026: every 5 ticks: the give buttons; while somebody is in the fens (or within 32): the heads of the pools, the Master of the Causeway;
# every second the rest (fens/second)
# (T-053: nobody near and the Master not up: once a second, only that)
execute in minecraft:overworld run function last_ember:fens/gen/near
execute store result score #gt le.fn run time query gametime
execute if score #near le.fn matches 0 unless score #ms le.fn matches 1 run return run function last_ember:fens/far
schedule function last_ember:fens/loop 5t replace
execute as @a[scores={le.fgive=1..}] at @s run function last_ember:fens/give_trig
execute if score #near le.fn matches 1.. in minecraft:overworld run function last_ember:fens/gen/pools
execute in minecraft:overworld run function last_ember:fens/gen/master_check
scoreboard players add #t20 le.fn 1
execute if score #t20 le.fn matches 4.. in minecraft:overworld run function last_ember:fens/second
