# TEST/ADMIN: the treasury r2_tide again closed and full (its main items by the current layout; a taken staff can repeat)
execute in minecraft:overworld run setblock -1209 67 -151 minecraft:air replace
function last_ember:vault/gen/build_r2_tide
scoreboard players set #o.r2_tide le.vt 0
advancement revoke @a only last_ember:vault/open_r2_tide
