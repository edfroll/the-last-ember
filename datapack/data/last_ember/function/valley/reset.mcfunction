# T-042: ADMIN: the pass and the vale as new: the rockfalls quiet and ready, the skeletons, the acquaintances, the font for everybody, the
# Keeper and the click boxes again, the vale not faded. Vials in the bags stay
function last_ember:valley/unfade
function last_ember:valley/gen/rock_stop
scoreboard players set #rc1 le.vl 0
scoreboard players set #rc2 le.vl 0
scoreboard players set #sk1 le.vl 0
scoreboard players set #sk2 le.vl 0
scoreboard players set #sk3 le.vl 0
execute as @e[type=minecraft:skeleton,tag=le.osk] at @s run function last_ember:valley/sk_vanish
scoreboard players add #met le.vl 1
scoreboard players set @a le.hlc 0
scoreboard players add #kgen le.vl 1
scoreboard players set #stands le.vl 0
