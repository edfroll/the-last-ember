# every 5 ticks: who puts the ring on (who wears it: ring/on_tick, every tick)
schedule function last_ember:ring/tick 5t replace
execute as @a[tag=le.race.halfling,tag=!le.ringon] if items entity @s armor.head minecraft:amethyst_shard[minecraft:custom_data~{le_ring:1b}] at @s run function last_ember:ring/own_check
execute as @a[tag=!le.race.halfling] if items entity @s armor.head minecraft:amethyst_shard[minecraft:custom_data~{le_ring:1b}] at @s run function last_ember:ring/refuse {m:"Кольцо не для тебя"}
