# T-004 zones: called from last_ember:load
scoreboard objectives add le.z dummy
scoreboard objectives add le.pcx dummy
scoreboard objectives add le.pcz dummy
scoreboard objectives add le.zsig dummy
scoreboard objectives add le.prl minecraft.used:minecraft.ender_pearl
scoreboard players set #fly le.z 1
scoreboard players set #pearl le.z 0
scoreboard players reset * le.zsig
scoreboard players set #64 le.z 64
scoreboard players set #4 le.z 4
function last_ember:zones/gen/init
# T-053: the indexes may have changed: nothing is known of anybody's cell (zones/slots)
function last_ember:zones/slots
schedule function last_ember:zones/loop 1t replace
schedule function last_ember:zones/fifth 1t replace
