# every 5 ticks while a player is in Р2
function last_ember:treasury/gen/ice/loop5
# T-049
function last_ember:treasury/gen/tide/loop5
function last_ember:treasury/gen/carrack/loop5
# T-051
function last_ember:treasury/gen/thorns/loop5
# T-052
execute unless score #lair_hold le.tr matches 1 run function last_ember:treasury/gen/lair_f/loop5
execute unless score #lair_hold le.tr matches 1 run function last_ember:treasury/gen/lair_h/loop5
