# every 5 ticks: the properties of the Ember (from the carrier; the chapters done: 1 Light, 2 Warmth, 3 Call (on use), 4 Gaze, 5 Flame)
schedule function last_ember:altar/ember_loop 5t replace
tag @a[tag=le.warm] remove le.warm
execute as @a[tag=le.carrier] at @s run function last_ember:altar/ember_tick
# (#eml le.alt: a light may be standing: altar/light_here; once a second altar/loop asks the world, T-053)
execute if score #eml le.alt matches 1 unless entity @a[tag=le.carrier] run function last_ember:altar/light_off
