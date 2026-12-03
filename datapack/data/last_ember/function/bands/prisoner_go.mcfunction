# T-036: the freed prisoner leaves (nobody within 32): gone without drops; the post stays with its empty chains
execute as @e[tag=le.bpent] run function last_ember:bands/vanish
scoreboard players set #pr le.bd 2
function last_ember:bands/save
