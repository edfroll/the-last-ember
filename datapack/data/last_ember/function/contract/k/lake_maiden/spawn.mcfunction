# generated (tools/build/hunt_dp.py): the maiden in the lake (macro, gen/spawn_<id>)
$data modify storage last_ember:contracts sp set value {id:"$(id)",n:$(n),hp:$(hp),max:$(max),hpm:$(hpm),dmg:$(dmg),arm:$(arm)}
function last_ember:contract/k/lake_maiden/summon with storage last_ember:contracts sp
execute as @e[tag=le.cnewm] run function last_ember:contract/k/new with storage last_ember:contracts sp

execute as @e[type=minecraft:drowned,tag=le.hmaid] run function last_ember:contract/k/lake_maiden/fresh
