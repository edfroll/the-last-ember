# every tick: the event of an altar while one runs (#evn le.alt, set by altar/event_start and by the load; gen/event_tick puts it out); the hands of the
# carrier once the Ember can call (chapter III)
schedule function last_ember:altar/tick 1t replace
execute if score #evn le.alt matches 1 run function last_ember:altar/gen/event_tick
execute if score #chapters le.alt matches 3.. as @a[tag=le.carrier] at @s run function last_ember:altar/ember_hands
