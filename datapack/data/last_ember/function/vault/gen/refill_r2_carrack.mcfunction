# TEST/ADMIN: the treasury r2_carrack again closed and full (its main items by the current layout; a taken staff can repeat)
execute in minecraft:overworld run setblock -1349 45 -259 minecraft:air replace
function last_ember:vault/gen/build_r2_carrack
scoreboard players set #o.r2_carrack le.vt 0
advancement revoke @a only last_ember:vault/open_r2_carrack
