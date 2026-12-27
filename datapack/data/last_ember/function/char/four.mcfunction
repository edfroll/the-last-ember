# every 4 ticks: the cauldrons; every fifth time the slow things
schedule function last_ember:char/four 4t replace
function last_ember:potion/cauldron_all
scoreboard players add #cs le.e 1
execute if score #cs le.e matches 5.. run function last_ember:char/slow
