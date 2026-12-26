# T-034: every 5 ticks: an owner asleep wakes when a player alive comes into its lair (only with the lair loaded and a player within 64)
# T-039: #lair_hold le.tr 1 (tools/build/path_traps_walk.sh): the lair owners of the main path stay asleep while the bot walks the lairs
schedule function last_ember:treasury/loop 5t replace
function last_ember:treasury/gen/ogre/loop5
function last_ember:treasury/gen/grotto/loop5
function last_ember:treasury/gen/tower/loop5
function last_ember:treasury/gen/mill/loop5
execute unless score #lair_hold le.tr matches 1 run function last_ember:treasury/gen/lair_a/loop5
execute unless score #lair_hold le.tr matches 1 run function last_ember:treasury/gen/lair_b/loop5
function last_ember:treasury/gen/ice/loop5
# T-049
function last_ember:treasury/gen/tide/loop5
function last_ember:treasury/gen/carrack/loop5
# T-051
function last_ember:treasury/gen/thorns/loop5
# T-052
execute unless score #lair_hold le.tr matches 1 run function last_ember:treasury/gen/lair_f/loop5
execute unless score #lair_hold le.tr matches 1 run function last_ember:treasury/gen/lair_h/loop5
