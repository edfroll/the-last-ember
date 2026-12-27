# every tick: the wounded players, the lab samples and the monsters of the contracts (lab/live); every second the loose parts are cleaned up (lab/second)
# #lab le.l (T-053): 1 when there is a body; every summon of one sets it, lab/second asks the world (a chunk with a body has loaded, the last is gone)
schedule function last_ember:lab/tick 1t replace
execute if score #lab le.l matches 1 run function last_ember:lab/live
execute as @a[tag=le.wound] at @s run function last_ember:wound/tick
