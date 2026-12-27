# every tick: the traps that are running (#any le.tr: set by every start and by every trap that still runs, T-053). Who steps where is asked by
# zones/run (every 5 ticks), the opened chests by trap/fifth, the hints, the build, the slow things by trap/second
schedule function last_ember:trap/tick 1t replace
execute if score #any le.tr matches 1 run function last_ember:trap/gen/tick
