# T-056: every 5 ticks from post/quick: the title, the last flight, the lock, those who came back into the shaft
execute unless score #ride le.wl matches 2 as @a[tag=le.lift] at @s run function last_ember:wall/back
function last_ember:wall/gen/title
function last_ember:wall/gen/torn_quick
