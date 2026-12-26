# every 5 ticks while some contract is taken (T-053)
execute store result score #gt le.ct run time query gametime
scoreboard players add #q le.ct 1
scoreboard players operation #half le.ct = #q le.ct
scoreboard players operation #half le.ct %= #2 le.ct
execute as @a[gamemode=!spectator,gamemode=!creative] at @s run function last_ember:contract/locate
function last_ember:contract/gen/fast
