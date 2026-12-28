# T-056: altar/reset {chapter:2} (test/admin): the gate on the crest and the cage as before the end of chapter II
function last_ember:gate/close {id:"wall_gates"}
scoreboard players set #ride le.wl 0
scoreboard players set #lift le.wl 0
scoreboard players set #cage le.wl 0
data merge storage last_ember:wall {lift:0,cage:0}
execute in minecraft:overworld as @a[tag=le.lift] at @s run function last_ember:wall/back
execute in minecraft:overworld run function last_ember:wall/gen/strays
execute in minecraft:overworld run function last_ember:wall/gen/sync
