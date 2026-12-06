# generated: the next generation of r1_ring: every copy in play goes
execute store result score #g le.ct run data get storage last_ember:contracts gen.r1_ring
scoreboard players add #g le.ct 1
execute store result storage last_ember:contracts gen.r1_ring int 1 run scoreboard players get #g le.ct
data modify storage last_ember:contracts tmp set value {key:"r1_ring"}
data modify storage last_ember:contracts tmp.gen set from storage last_ember:contracts gen.r1_ring
function last_ember:fens/invalid with storage last_ember:contracts tmp
