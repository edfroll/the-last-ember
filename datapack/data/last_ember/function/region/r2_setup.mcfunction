# T-042: "a living player is in Р2", called from last_ember:load.
#   #r2 le.reg        1 while a living player (not a spectator; a creative one keeps the cell he had) is in the cells of Р2, else 0. Every
#                     cycle of a place of Р2 starts with it. New once a second from the cells the zones keep on the player (le.pcx, le.pcz)
#   #r2_hold le.reg   ADMIN (shots, tests): 1 = the flag stays 1 (a camera in spectator)
# The cycles: function tags #last_ember:r2/second (once a second) and #last_ember:r2/quick (every 5 ticks); both run in the overworld and
# only while #r2 is 1. A place adds its function to the tags and no schedule of its own.
scoreboard objectives add le.reg dummy
scoreboard players set #r2 le.reg 0
scoreboard players set #r2q le.reg 0
execute unless score #r2_hold le.reg matches 0..1 run scoreboard players set #r2_hold le.reg 0
schedule clear last_ember:region/r2_quick
schedule function last_ember:region/r2_second 20t replace
