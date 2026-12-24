# T-048: ADMIN: the tunnel as new: the spiders and the signs anew
execute as @e[type=minecraft:cave_spider,tag=le.tsp] run function last_ember:tunnel/vanish
kill @e[type=#last_ember:tunnel_ents,tag=le.tusign]
function last_ember:tunnel/gen/spiders_none
