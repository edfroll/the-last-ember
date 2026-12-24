# TEST/ADMIN: the treasury r2_ice again closed and full (its main items by the current layout; a taken staff can repeat)
execute in minecraft:overworld run setblock -821 191 -184 minecraft:air replace
function last_ember:vault/gen/build_r2_ice
scoreboard players set #o.r2_ice le.vt 0
advancement revoke @a only last_ember:vault/open_r2_ice
