# T-056: ADMIN: the Gates of the Wall as in a new world (the players near: the title again)
function last_ember:wall/lock
scoreboard players set #torn le.wl 0
data modify storage last_ember:wall torn set value 0
function last_ember:wall/gen/torn_sync
tag @a remove le.wallseen
scoreboard players reset @a le.wlw
scoreboard players reset @a le.wlq
