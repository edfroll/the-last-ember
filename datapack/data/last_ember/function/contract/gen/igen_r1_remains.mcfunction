# generated: the next generation of r1_remains: every copy in play goes
execute store result score #g le.ct run data get storage last_ember:contracts gen.r1_remains
scoreboard players add #g le.ct 1
execute store result storage last_ember:contracts gen.r1_remains int 1 run scoreboard players get #g le.ct
data modify storage last_ember:contracts tmp set value {key:"r1_remains"}
data modify storage last_ember:contracts tmp.gen set from storage last_ember:contracts gen.r1_remains
function last_ember:fens/invalid with storage last_ember:contracts tmp
