# T-056: as/at a player who turned the crank in the cage: three seconds to step in (a second pull is silent)
execute unless score #ride le.wl matches 0 run return 0
execute unless entity @s[gamemode=!spectator] run return 0
execute unless function last_ember:wall/gen/inside run return 0
execute unless function last_ember:wall/gen/loaded run return 0
scoreboard players set #ride le.wl 1
scoreboard players set #t le.wl 0
function last_ember:wall/gen/notice
schedule function last_ember:wall/tick 1t replace
