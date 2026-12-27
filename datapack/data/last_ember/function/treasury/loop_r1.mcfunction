# every 5 ticks while a player is in Р1 outside the Refuge or in lair a under it (#r1t le.tr, treasury/second)
# T-039: #lair_hold le.tr 1 (tools/build/path_traps_walk.sh): the lair owners of the main path stay asleep while the bot walks the lairs
function last_ember:treasury/gen/ogre/loop5
function last_ember:treasury/gen/grotto/loop5
function last_ember:treasury/gen/tower/loop5
function last_ember:treasury/gen/mill/loop5
execute unless score #lair_hold le.tr matches 1 run function last_ember:treasury/gen/lair_a/loop5
execute unless score #lair_hold le.tr matches 1 run function last_ember:treasury/gen/lair_b/loop5
