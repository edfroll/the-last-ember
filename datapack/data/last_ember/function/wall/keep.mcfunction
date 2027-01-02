# T-056: as/at a passenger, every tick: a gap in his ticks = he left the game and is back (vanilla brings his seat with him): to the station; a dead one rides no more
# (a dead one keeps his seat until he wakes: @e does not find him)
execute unless entity @e[type=minecraft:player,distance=..0.1] run return run tag @s remove le.lift
scoreboard players operation #d le.wl = #n le.wl
scoreboard players operation #d le.wl -= @s le.wlt
scoreboard players operation @s le.wlt = #n le.wl
execute unless score #d le.wl matches 0..2 run return run function last_ember:wall/back
execute unless score @s le.wlg = #gen le.wl run return run function last_ember:wall/back
execute on vehicle if entity @s[tag=le.wlseat] run return 1
function last_ember:wall/gen/mount
