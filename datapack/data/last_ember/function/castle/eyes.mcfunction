# the eyes of the colossi (every 5 ticks at the castle, else once a second): asleep again when nobody is waking or flying and the time is up; empty
# in the faded lake
execute if score #eyes le.cas matches 1..2 if score #gt le.cas >= #eyet le.cas unless entity @a[tag=le.cwake] unless entity @a[tag=le.cfly] run scoreboard players set #eyes le.cas 0
execute if score #faded le.cas matches 1 run scoreboard players set #eyes le.cas 3
execute if score #faded le.cas matches 0 if score #eyes le.cas matches 3 run scoreboard players set #eyes le.cas 0
execute unless score #eyesv le.cas = #eyes le.cas in minecraft:overworld run function last_ember:castle/gen/eyes_sync
