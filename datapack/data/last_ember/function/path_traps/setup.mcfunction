# T-039: the traps and the lairs on the main path of R1, called from last_ember:load. Blocks: tools/build/r1_path_traps.py (offline);
# the generated part: function/path_traps/gen/* (decor, notes, hints), the traps pt_* of traps/traps.txt (T-016), the owners of the lairs
# function/treasury/gen/lair_<a|b>/* (the scheme of T-034, set up in treasury/setup) — tools/build/path_traps_dp.py.
scoreboard objectives add le.pth dummy
scoreboard objectives add le.lwin dummy
scoreboard players add #path_off le.tr 0
schedule clear last_ember:path_traps/second
schedule function last_ember:path_traps/second 20t replace
