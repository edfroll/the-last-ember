# T-057: the cold of the White Silence, called from last_ember:load. The whole count is once a second (cold/second in the tag r3/second), players in
# survival and adventure only.
#   le.cold   (player) the cold 0..2400: stages at 1200 / 1800 / 2400 (cold/state)
#   le.coldt  (player) the gametime of the last count: more than 20 s without one = the cold starts from 0 (out of the cold, out of the game)
#   le.cst    (player) the stage shown last 0..3; le.cfl seconds to the next row of snowflakes, le.cdm seconds of freezing since the last damage
#   le.cfw    (player) 1 = a lit campfire within 4 at the last search; le.cfs seconds to the next search
#   le.hot    (player) the gametime until which the hot stew keeps the cold away
#   le.line   (player) seconds another line above the hotbar is still left alone: whoever writes there sets 3 (T-057 put it before every such line)
#   #max      (for the tests) the highest cold anybody had
# Switches (le.reg): #cold_off 1 = no cold at all (the bot, tests). A chestplate with custom_data le_nocold = no cold (the Rime Cloak, a later task)
scoreboard objectives add le.cold dummy
scoreboard objectives add le.coldt dummy
scoreboard objectives add le.cst dummy
scoreboard objectives add le.cfl dummy
scoreboard objectives add le.cdm dummy
scoreboard objectives add le.cfw dummy
scoreboard objectives add le.cfs dummy
scoreboard objectives add le.hot dummy
scoreboard objectives add le.line dummy
execute unless score #cold_off le.reg matches 0..1 run scoreboard players set #cold_off le.reg 0
scoreboard players set #max le.cold 0
scoreboard players set #h le.cold 0
