# T-054: "a living player is in Р3", called from last_ember:load (the pattern of region/r2_setup, T-042).
#   #r3 le.reg        1 while a living player (not a spectator) is north of the Wall, else 0. New once a second. Every cycle of a place of Р3
#                     starts with it
#   #r3_hold le.reg   ADMIN (shots, tests): 1 = the flag stays 1 (a camera in spectator)
# The cycles: function tags #last_ember:r3/second (once a second) and #last_ember:r3/quick (every 5 ticks); both run in the overworld and
# only while #r3 is 1. A place adds its function to the tags and no schedule of its own.
scoreboard objectives add le.reg dummy
scoreboard players set #r3 le.reg 0
scoreboard players set #r3q le.reg 0
execute unless score #r3_hold le.reg matches 0..1 run scoreboard players set #r3_hold le.reg 0
schedule clear last_ember:region/r3_quick
schedule function last_ember:region/r3_second 20t replace
