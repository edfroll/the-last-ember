# every tick: players in transfer, ender pearls over the borders (#pearl le.z of the zones' loop: one flies), players after a chorus fruit; every 5
# ticks, in the tick of the zones' check, the triggers and the sky guard; every second the visuals
schedule function last_ember:gate/loop 1t replace
execute as @a[tag=le.sct] at @s run function last_ember:gate/sc_tick
execute if score #pearl le.z matches 1 as @e[type=minecraft:ender_pearl] at @s if entity @s[y=316,dy=2000] run function last_ember:gate/gen/pearl
execute as @a[tag=le.chorus] at @s run function last_ember:gate/chorus_check
