# T-056: every second, a living player in the six cells of the Post and the Gates (from post/place)
execute unless score #ride le.wl matches 2 as @a[tag=le.lift] at @s run function last_ember:wall/back
execute unless score #ride le.wl matches 2 run function last_ember:wall/gen/strays
execute unless score #ride le.wl matches 2 if entity @e[type=#last_ember:shortcut_pets,tag=le.wlpet,limit=1] run function last_ember:wall/gen/pets
function last_ember:wall/gen/sync
function last_ember:wall/gen/ents
function last_ember:wall/gen/torn_sync
